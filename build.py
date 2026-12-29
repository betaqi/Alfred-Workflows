"""Build the three Alfred 6 packages exclusively from the checked-in sources."""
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
}


def build(slug):
    folder = ROOT / 'src' / slug
    # List each member explicitly. Never archive the workflow directory or its preferences.
    files = {name: folder / name for name in ('info.plist', 'icon.png')}
    if slug == 'frontend-toolkit':
        for name in ('projects.py', 'Developer.alfredui/run', 'Developer.alfredui/devlib.py',
                     'Developer.alfredui/ui.json'):
            files[name] = folder / name
    else:
        files['Results.alfredui/ui.json'] = folder / 'Results.alfredui/ui.json'
        files['Results.alfredui/run'] = ROOT / 'src' / 'ai_common.py'

    info = plistlib.loads(files['info.plist'].read_bytes())
    if info.get('variables'):
        raise ValueError(f'{slug} contains saved workflow variables')
    for entry in info['userconfigurationconfig']:
        if entry['variable'] in ('modelEndpoint', 'modelName', 'modelKey') and entry['config']['default']:
            raise ValueError(f'{slug} contains a model setting')
    archive = io.BytesIO()
    with ZipFile(archive, 'w') as zip_file:
        for name, path in files.items():
            if not path.resolve().is_relative_to(ROOT / 'src') or path.is_symlink():
                raise ValueError(f'Unexpected source for {name}')
            data = path.read_bytes()
            if name.endswith('ui.json'):
                json.loads(data)
            entry = ZipInfo(name)
            entry.create_system = 3
            executable = name.endswith('/run') or name == 'projects.py'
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
