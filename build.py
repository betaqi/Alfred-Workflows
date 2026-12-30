"""Build Alfred 6 packages exclusively from the checked-in sources."""
import io
import json
import plistlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
PACKAGES = {
    'ai-translation': 'AI Translation',
    'ai-variable': 'AI generated var',
    'frontend-toolkit': 'Frontend Dev Toolkit',
    'port-checker': 'Port Checker UI',
    'simple-diff': 'Simple Diff UI',
}


def build(slug):
    folder = ROOT / 'src' / slug
    # List each member explicitly. Never archive the workflow directory or its preferences.
    files = {name: folder / name for name in ('info.plist', 'icon.png')}
    if slug == 'frontend-toolkit':
        for name in ('projects.py', 'Developer.alfredui/run', 'Developer.alfredui/devlib.py',
                     'Developer.alfredui/ui.json', 'Projects.alfredui/run', 'Projects.alfredui/ui.json'):
            files[name] = folder / name
        for name in ('listeners.py', 'network.py'):
            files['Projects.alfredui/' + name] = ROOT / 'src/port-checker/Ports.alfredui' / name
    elif slug == 'port-checker':
        for name in ('ui.json', 'actions.py', 'listeners.py', 'network.py', 'qr.js'):
            files['Ports.alfredui/' + name] = folder / 'Ports.alfredui' / name
    elif slug == 'simple-diff':
        for name in ('LICENSE', 'Compare.alfredui/ui.json', 'Compare.alfredui/compare.py'):
            files[name] = folder / name
    else:
        files['Results.alfredui/ui.json'] = folder / 'Results.alfredui/ui.json'
        files['Results.alfredui/run'] = ROOT / 'src' / 'ai_common.py'

    info = plistlib.loads(files['info.plist'].read_bytes())
    if info.get('variables'):
        raise ValueError(f'{slug} contains saved workflow variables')
    for entry in info['userconfigurationconfig']:
        if entry['variable'] == 'modelKey':
            raise ValueError(f'{slug} contains a legacy API key field')
        if entry['variable'] in ('modelEndpoint', 'modelName') and entry['config']['default']:
            raise ValueError(f'{slug} contains a model setting')
    archive = io.BytesIO()
    with ZipFile(archive, 'w') as zip_file:
        for name, path in files.items():
            if not path.resolve().is_relative_to(ROOT / 'src') or path.is_symlink():
                raise ValueError(f'Unexpected source for {name}')
            data = path.read_bytes()
            if name.endswith('ui.json'):
                ui = json.loads(data)
                if 'modelKey' in ui.get('variablesconfig', {}):
                    raise ValueError(f'{slug} exports a legacy API key variable')
            entry = ZipInfo(name)
            entry.create_system = 3
            executable = name.endswith(('/run', '/actions.py', '/compare.py')) or name == 'projects.py'
            entry.external_attr = (0o100755 if executable else 0o100644) << 16
            zip_file.writestr(entry, data, compress_type=ZIP_DEFLATED)
    return archive.getvalue()


if __name__ == '__main__':
    output = ROOT / 'workflows'
    output.mkdir(exist_ok=True)
    for slug, title in PACKAGES.items():
        path = output / (title + '.alfredworkflow')
        path.write_bytes(build(slug))
        print(path.relative_to(ROOT))
