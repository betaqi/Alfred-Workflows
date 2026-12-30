import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

src = Path(__file__).resolve().parents[1]/'src'
panel = src/'frontend-toolkit'/'Projects.alfredui'
sys.path.insert(0, str(src/'port-checker'/'Ports.alfredui'))
loader = importlib.machinery.SourceFileLoader('project_panel', str(panel/'run'))
app = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(app)


class PanelTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.home = base/'home'
        self.path = str(self.home/'Projects/sample-web')
        self.external = base/'other projects'/'示例项目'
        for project in (Path(self.path), self.external):
            project.mkdir(parents=True)
            (project/'package.json').touch()
        self.rows = [
            dict(port=5173, cwd=self.path+'/src', uid=os.getuid(), address='*', name='node'),
            dict(port=4000, cwd=self.path+'-other', uid=os.getuid(), address='*'),
            dict(port=8080, cwd=self.path, uid=os.getuid()+1, address='*'),
        ]
        for p in (patch.object(app, 'scan', side_effect=lambda: self.rows),
                  patch.object(Path, 'home', return_value=self.home),
                  patch.object(app.projects, 'HISTORY', base/'recent-projects.json'),
                  patch.dict(os.environ, {'project_roots': '~/Projects'})):
            p.start()
            self.addCleanup(p.stop)

    def test_roots(self):
        ui = json.loads((panel/'ui.json').read_text())
        self.assertEqual(ui['variablesconfig']['project_roots'], {'src': 'variable', 'scriptenv': True})
        os.environ['project_roots'] = str(self.external.parent)
        row, = app.run('refresh')['variables']['entries']
        self.assertEqual(row['folder.text'], str(self.external))

    def test_match(self):
        result = app.run('refresh')
        row, = result['variables']['entries']
        self.assertEqual(row['folder.text'], '~/Projects/sample-web')
        self.assertEqual(row['ports.text'], ':5173')
        self.assertIn('5173', row['terms'].split())
        self.assertIn('sample web', row['terms'])
        self.assertIn('terms', result['update']['ids']['results']['data']['filter']['args'])
        self.assertIn('运行中', row['state.text'])
        with patch.object(app, 'scan', side_effect=OSError):
            self.assertIn('未知', app.run('refresh')['variables']['entries'][0]['state.text'])

    @patch('subprocess.run')
    def test_launch(self, launch):
        for op in ['web', 'term']:
            self.assertIn('finish', app.run(op, self.path))
            self.assertIn(self.path, app.projects.recent_paths())
        self.assertNotIn('finish', app.run('term', ''))
        self.assertNotIn('finish', app.run('web', str(self.external)))
        self.assertEqual(launch.call_count, 2)

    @patch('subprocess.run')
    def test_browser(self, launch):
        self.assertIn('finish', app.run('preview', self.path))
        launch.assert_called_once_with(['/usr/bin/open', 'http://127.0.0.1:5173'], check=True)
        self.assertEqual(app.projects.recent_paths(), [self.path])
        launch.reset_mock()
        self.rows.append(dict(self.rows[0], port=3000))
        self.assertIn('sheet', app.run('preview', self.path))
        self.assertNotIn('finish', app.run('preview', self.path, '123'))
        launch.assert_not_called()
        self.assertIn('finish', app.run('preview', self.path, '3000'))
        launch.assert_called_once_with(['/usr/bin/open', 'http://127.0.0.1:3000'], check=True)
        self.rows.clear()
        self.assertNotIn('finish', app.run('preview', self.path))
