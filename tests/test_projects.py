import sys
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'/'frontend-toolkit'))
import projects


class ProjectTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.home = self.base/'home'
        self.history = self.base/'data/recent-projects.json'
        history = patch.object(projects, 'HISTORY', self.history)
        history.start()
        self.addCleanup(history.stop)
        env = patch.dict(os.environ, {'project_roots': ''})
        env.start()
        self.addCleanup(env.stop)
        for marker in [
            'home/Desktop/sample-web/package.json',
            'home/Desktop/backend/pom.xml',
            'home/Desktop/node_modules/fake/package.json',
            'home/Desktop/notes/readme.md',
            'home/Desktop/sample-web/child/package.json',
            'home/Projects/示例/A Vue 项目/.git',
            'home/Projects/team/.idea',
            'home/Projects/team/dashboard/package.json',
            'home/Projects/empty/.idea',
            '外部 Test/示例项目/pyproject.toml',
        ]:
            path = self.base/marker
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        (self.home/'Desktop/link').symlink_to(self.home/'Desktop/sample-web')

    def test_discovery_and_search(self):
        items = projects.results('', self.home)
        self.assertEqual({row['title'] for row in items}, {'sample-web', 'backend', 'A Vue 项目', 'dashboard'})
        self.assertIn(items[0]['title'], {'sample-web', 'dashboard'})
        self.assertEqual(projects.results('TEAM dash', self.home)[0]['title'], 'dashboard')
        self.assertEqual(projects.results('sample web', self.home)[0]['title'], 'sample-web')
        self.assertFalse(projects.results('nonexistent', self.home)[0]['valid'])

    def test_depth(self):
        for name in ['Projects/team/group/demo', 'Projects/team/staging/group/deep',
                     'Projects/team/node_modules/ignored', 'Desktop/sample-web/sub/nested']:
            path = self.home/name
            path.mkdir(parents=True)
            (path/'package.json').touch()
        self.assertEqual([r['title'] for r in projects.results('group', self.home)], ['demo'])
        self.assertFalse(projects.results('nested', self.home)[0]['valid'])

    @patch('projects.subprocess.run')
    def test_recent(self, run):
        backend = str(self.home/'Desktop/backend')
        other = self.home/'Projects/team/backend'
        other.mkdir(parents=True)
        (other/'pom.xml').touch()

        def paths(query=''):
            return [row['arg'] for row in projects.results(query, self.home)]

        self.assertFalse(self.history.exists())
        projects.launch('web', backend)
        self.assertEqual(paths()[0], backend)
        projects.launch('term', str(other))
        self.assertEqual(paths()[:2], [str(other), backend])
        projects.launch('term', backend)
        self.assertEqual(paths('back'), [backend, str(other)])
        self.assertEqual(json.loads(self.history.read_text()), [backend, str(other)])
        run.side_effect = subprocess.CalledProcessError(1, 'open')
        with self.assertRaises(subprocess.CalledProcessError):
            projects.launch('web', str(other))
        self.assertEqual(paths()[:2], [backend, str(other)])
        (self.home/'Desktop/backend/pom.xml').unlink()
        self.assertEqual(paths('backend'), [str(other)])

    @patch('projects.subprocess.run')
    def test_unavailable_history(self, run):
        self.history.parent.mkdir()
        self.history.write_text('incomplete')
        self.assertEqual(projects.results('sample', self.home)[0]['title'], 'sample-web')
        self.history.unlink()
        self.history.mkdir()
        projects.launch('web', str(self.home/'Desktop/backend'))
        run.assert_called_once()

    def test_paths(self):
        item, = projects.results('示例 vue', self.home)
        path = str(self.home/'Projects/示例/A Vue 项目')
        self.assertEqual(item['arg'], path)
        self.assertEqual(item['mods']['cmd']['arg'], path)
        self.assertIn('~/Projects/示例/A Vue 项目', item['subtitle'])
        self.assertIn('⌘↩', item['subtitle'])
        self.assertEqual(json.loads(json.dumps(item)), item)

    def test_configured_roots(self):
        external = self.base/'外部 Test'
        alias = self.home/'alias'
        alias.symlink_to(external)
        os.environ['project_roots'] = (
            f' ~/Projects/team \n~/Projects\n~/Projects/\n{external}\n\n~/alias\ninvalid\n~/absent\n'
        )
        rows = projects.results('', self.home)
        self.assertCountEqual([x['title'] for x in rows], ['A Vue 项目', 'dashboard', '示例项目'])
        self.assertIn(str(external/'示例项目'), projects.results('示例项目', self.home)[0]['subtitle'])
        os.environ['project_roots'] = 'relative\n~/missing'
        self.assertFalse(projects.results('', self.home)[0]['valid'])

    @patch('projects.subprocess.run')
    def test_open(self, run):
        path = self.home/'项目 & "$(no)"'
        path.mkdir()
        projects.launch('web', str(path))
        run.assert_called_once_with(['/usr/bin/open', '-a', '/Applications/WebStorm.app', str(path)], check=True)
        run.reset_mock()
        projects.launch('term', str(path))
        run.assert_called_once_with(['/usr/bin/open', '-na', '/Applications/Ghostty.app', '--args',
                                     '--working-directory=' + str(path)], check=True)
        run.reset_mock()
        with self.assertRaises(SystemExit):
            projects.launch('web', str(path/'missing'))
        run.assert_not_called()
