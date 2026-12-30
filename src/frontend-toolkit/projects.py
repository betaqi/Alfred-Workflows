#!/usr/bin/python3 -I
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

DEFAULT_ROOTS = '~/Desktop\n~/Projects'
SKIP = {'node_modules', 'target', 'venv', 'build', 'dist', 'vendor', 'out'}
MARKERS = {'.git', 'package.json', 'pom.xml', 'pyproject.toml', 'build.gradle', 'build.gradle.kts'}
HISTORY = Path(os.getenv('alfred_workflow_data') or
               Path.home()/'Library/Application Support/Alfred/Workflow Data/org.alfredworkflows.frontend.toolkit')/'recent-projects.json'


def recent_paths():
    try:
        paths = json.loads(HISTORY.read_text())
    except (OSError, ValueError):
        return []
    return paths if isinstance(paths, list) and all(isinstance(p, str) for p in paths) else []


def remember(path):
    paths = [path] + [p for p in recent_paths() if p != path]
    try:
        HISTORY.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=HISTORY.parent) as folder:
            pending = Path(folder)/HISTORY.name
            pending.write_text(json.dumps(paths, ensure_ascii=False))
            pending.replace(HISTORY)
    except OSError:
        pass  # The project has already opened even if history cannot be saved.


def discover(root, depth=3):
    try:
        entries = os.scandir(root)
    except OSError:
        return
    with entries:
        for entry in entries:
            if entry.name.startswith('.') or entry.name in SKIP:
                continue
            try:
                if not entry.is_dir(follow_symlinks=False):
                    continue
                names = set(os.listdir(entry.path))
                modified = entry.stat().st_mtime
            except OSError:
                continue
            path = Path(entry.path)
            if MARKERS & names:
                yield path, 'package.json' in names, modified
                continue
            children = list(discover(path, depth-1)) if depth > 1 else []
            if children:
                yield from children
            elif '.idea' in names and any(not n.startswith('.') for n in names):
                yield path, False, modified


def project_roots(home):
    roots = set()
    configured = os.environ.get('project_roots', '').strip() or DEFAULT_ROOTS
    for line in configured.splitlines():
        value = line.strip()
        path = home/value[2:] if value.startswith('~/') else Path(value)
        if not path.is_absolute():
            continue
        try:
            roots.add(path.resolve(strict=True))
        except (OSError, RuntimeError):
            continue
    return roots


def display_path(path, home):
    return f'~/{path.relative_to(home)}' if path.is_relative_to(home) else str(path)


def results(query, home):
    home = home.resolve()
    terms = query.casefold().split()
    recent = {path: i for i, path in enumerate(recent_paths())}
    matches = {}
    for root in project_roots(home):
        for path, frontend, modified in discover(root):
            project = str(path.relative_to(root)).casefold()
            if all(t in project for t in terms):
                matches[path] = (recent.get(str(path), len(recent)), not frontend, -modified, path)
    items = []
    for _, _, _, path in sorted(matches.values()):
        display = display_path(path, home)
        items.append({'title': path.name, 'arg': str(path),
                      'subtitle': f'{display}    ↩ WebStorm    ⌘↩ Ghostty',
                      'mods': {'cmd': {'arg': str(path), 'subtitle': f'用 Ghostty 打开 {display}'}}})
    return items or [{'title': '未找到匹配的项目' if terms else '未找到项目',
                      'subtitle': '检查项目名称、工作流中的项目目录和文件夹访问权限', 'valid': False}]


def launch(action, path):
    if not os.path.isabs(path) or not os.path.isdir(path):
        raise SystemExit('项目目录不存在')
    if action == 'web':
        args = ['-a', '/Applications/WebStorm.app', path]
    elif action == 'term':
        args = ['-na', '/Applications/Ghostty.app', '--args', '--working-directory=' + path]
    else:
        raise SystemExit('未知操作')
    subprocess.run(['/usr/bin/open', *args], check=True)
    remember(path)


if __name__ == '__main__':
    command = sys.argv[1]
    value = sys.argv[2] if len(sys.argv) > 2 else ''
    if command == 'list':
        print(json.dumps({'items': results(value, Path.home())}, ensure_ascii=False))
    else:
        launch(command, value)
