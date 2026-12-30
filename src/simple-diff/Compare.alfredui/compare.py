#!/usr/bin/python3 -I
"""Compare the two files written by the clipboard keyword, oldest first."""
from decimal import Decimal, InvalidOperation
from html import escape
import json
from pathlib import Path
import subprocess
import sys

MISSING = object()
PAGE = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<style>
:root {color-scheme:light dark;--green:#14673c;--red:#ab2629;--amber:#8b5600}
@media (prefers-color-scheme: dark) {
  :root {--green:#94e6ad;--red:#ffaaa8;--amber:#ffcf89}
}
body {margin:0;padding:0 8px 8px;color:CanvasText;background:Canvas;
      font:14px/1.55 ui-monospace,Menlo,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
div {padding:2px 12px;tab-size:4}
.head,.edit {margin-top:8px;font-weight:600;background:#80808014;border-radius:5px}
.edit {color:var(--amber)}
.add {color:var(--green);background:#29a55e20}
.del {color:var(--red);background:#e6474820}
</style></head><body>"""


def parse(text):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError('duplicate key')
        return obj

    def nonfinite(token):
        raise ValueError(token)

    obj = json.loads(text, object_pairs_hook=unique, parse_int=Decimal,
                     parse_float=Decimal, parse_constant=nonfinite)
    if not isinstance(obj, (list,dict)):
        raise ValueError('not structured JSON')
    return obj


def pretty(value, indent=''):
    if isinstance(value, Decimal):
        return str(value)
    if not value or not isinstance(value, (dict,list)):
        return json.dumps(value, ensure_ascii=False)
    pad = indent + '  '
    if isinstance(value, dict):
        opening, closing = '{', '}'
        lines = [pretty(key)+': '+pretty(value[key], pad) for key in sorted(value)]
    else:
        opening, closing = '[', ']'
        lines = [pretty(item, pad) for item in value]
    return opening+'\n'+pad+(',\n'+pad).join(lines)+'\n'+indent+closing


def changes(old, new, path='$'):
    if isinstance(old, dict) and isinstance(new, dict):
        for key in sorted(old.keys() | new.keys()):
            suffix = '.'+key if key.isidentifier() else '['+pretty(key)+']'
            yield from changes(old.get(key,MISSING), new.get(key,MISSING), path+suffix)
    elif isinstance(old, list) and isinstance(new, list):
        for i in range(max(len(old),len(new))):
            yield from changes(old[i] if i<len(old) else MISSING, new[i] if i<len(new) else MISSING, f'{path}[{i}]')
    elif type(old) is not type(new) or old != new:
        yield path, old, new


def structured(old, new):
    counts = {'add':0, 'del':0, 'edit':0}
    rows = []
    for path, before, after in changes(old,new):
        kind = 'add' if before is MISSING else 'del' if after is MISSING else 'edit'
        counts[kind] += 1
        rows.append((kind, {'add':'新增','del':'删除','edit':'修改'}[kind]+'  '+path))
        for value, sign, style in [(before,'- ','del'), (after,'+ ','add')]:
            if value is not MISSING:
                rows.append((style, sign+pretty(value).replace('\n','\n'+sign)))
    return 'JSON    新增 {add}    删除 {del}    修改 {edit}'.format(**counts), rows


def compare(previous, latest):
    try:
        return structured(parse(previous.read_text()), parse(latest.read_text()))
    except (ValueError, InvalidOperation, RecursionError):
        result = subprocess.run(['/usr/bin/diff','-u','-L','上一条','-L','最新一条',previous,latest],
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if result.returncode > 1 or result.returncode < 0:
            raise OSError()
        lines = result.stdout.decode(errors='replace').split('\n')
        styles = {'+':'add','-':'del','@':'head'}
        return '文本对比', [(styles.get(line[:1],''),line) for line in lines if line]


def run(folder):
    try:
        title, rows = compare(folder/'clip1.txt',folder/'clip0.txt')
        message = '两段 JSON 内容相同，已忽略对象字段顺序和格式。' if title.startswith('JSON') else '两段文本内容相同。'
    except OSError:
        title, rows, message = '剪贴板对比', [], '无法读取两条文本，请重新复制后再试。'
    def line(style, value):
        content = escape(value).replace('{','&#123;').replace('}','&#125;')
        return f'<div class="{style}">{content}</div>'
    body = ''.join(line(style, value) for style, value in rows) or line('head',message)
    text = '\n'.join(value for _,value in rows)
    return {'variables':{'difftext':text},'update':{'ids':{
        'title':{'text':title}, 'view':{'text':PAGE+body+'</body></html>'},
        'copy':{'enabled':bool(text)}}}}


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])), ensure_ascii=False).encode('utf-8','backslashreplace').decode())
