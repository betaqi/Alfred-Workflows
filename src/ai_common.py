#!/usr/bin/python3 -I
"""Alfred UI action. Read the model key from the local login keychain."""
import json
import os
import re
import subprocess
import sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

DOMAINS = {
    't': '这是技术/编程语境，优先使用 IT 业内通用术语，代码标识符、专有名词保留原样。',
    'tt': '这是日常生活语境，翻译要自然、地道、口语化。',
    'td': '这是正式文档语境，使用正式书面语，适合报告、邮件、说明文档。',
}
DIRECTIONS = {'auto': '自动判断方向（中译英或英译中）', 'en': '译为英文', 'zh': '译为中文'}
KINDS = {'word': '词语', 'tech': '技术术语', 'sentence': '句子', 'ui': '界面文案'}
RULES = {
    'word': '优先选最贴合语境的词性，每种词性只给一个对应词。字段为 pos（n. / v. / adj. / adv.）、t（译文）、st（简短中文释义）。',
    'tech': '这是技术术语或代码标识符。保留标识符原貌，给出目标语言中的通用叫法或简短释义，不要拆成句子。字段为 pos（术语）、t（译文）、st（用途）。',
    'sentence': '给出准确自然的译文。字段为 style（直译或意译）、t（译文）、st（10字以内的特点说明）。',
    'ui': '按按钮、提示或报错的实际语义翻译整段界面文案，保留占位符。给出自然简短的目标语言文案。字段为 style（标准或精简）、t（译文）、st（使用场景）。',
}


def classify(text):
    text = text.strip()
    if re.fullmatch(r'[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*(?:\(\))?', text, re.ASCII):
        if re.search(r'[._$()]|[a-z][A-Z]', text):
            return 'tech'
    if re.match(r'^(i|you|we|they|he|she|it|please)\s', text, re.I):
        return 'sentence'
    if len(text) <= 32 and not re.search(r'[。！？!?\n]', text):
        if (re.search(r'^(请(?!求)|已|未能|无法|是否|确认|正在|重新)|(?:成功|失败|完毕|超时|重试|(?:加载|提交|处理|保存)中[.…]*|不存在|无效|错误)$', text)
                or re.fullmatch(r'保存|取消|确定|删除|提交|登录|退出|继续|下一步|返回', text)
                or re.fullmatch(r'try again|retry|save( changes)?|cancel|sign (in|out)|loading\.*|request failed', text, re.I)):
            return 'ui'
    if re.search(r'[。！？，；,;.!?\n]', text):
        return 'sentence'
    chinese = re.findall(r'[一-龥]', text)
    if chinese:
        short = len(chinese) <= 4 and len(re.findall(r'[A-Za-z0-9]+', text)) <= 1
    else:
        short = len(text.split()) <= 2
    return 'word' if short else 'sentence'


def is_word(text):
    return classify(text) in ('word', 'tech')


def request_body(text, mode, direction, kind='auto'):
    system = os.environ.get('systemPrompt', '')
    if mode == 'var':
        user = ('请根据下列中文含义只给出一个最合适的英文变量名或方法名。使用小写 snake_case。'
                '只返回 JSON 数组，不要 Markdown 或额外解释。每项包含 t（英文名）和 st（中文释义）。'
                '示例：[{"st":"用户列表","t":"user_list"}]\n输入：' + text)
    else:
        system += ' ' + DOMAINS[mode]
        rule = RULES[classify(text) if kind == 'auto' else kind]
        user = (DIRECTIONS[direction] + '。' + rule + '首选译文放在第一项，仅在有明显不同且实用的译法时给出第二项。'
                '只返回 JSON 数组，最多两项，不要 Markdown 或额外解释。\n输入：' + text)
    body = {'model': os.environ['modelName'], 'temperature': 0.3 if mode == 'var' else 0.1,
            'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]}
    if mode == 'var':
        body['thinking'] = {'type': 'disabled'}
    return body


def local_key(mode):
    service = 'com.sunzsh.varname' if mode == 'var' else 'com.user.aitranslate'
    try:
        result = subprocess.run(['/usr/bin/security', 'find-generic-password', '-s', service,
                                 '-a', 'modelKey', '-w', os.path.expanduser('~/Library/Keychains/login.keychain-db')],
                                capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ''
    return result.stdout.decode().strip() if result.returncode == 0 else ''


def fetch(body, key):
    req = Request(os.environ['modelEndpoint'], data=json.dumps(body).encode(),
                  headers={'Content-Type': 'application/json'})
    req.add_unredirected_header('Authorization', 'Bearer ' + key)
    with urlopen(req, timeout=30) as response:
        return response.read().decode('utf-8')


def names(value):
    value = re.sub(r'\.vue$', '', value, flags=re.I)
    value = re.sub(r'([A-Z])([A-Z][a-z])', r'\1_\2', value)
    value = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', value)
    words = re.findall('[a-z0-9]+', value.lower())
    if not words or words[0][0].isdigit():
        return []
    snake = '_'.join(words)
    pascal = ''.join(word.capitalize() for word in words)
    camel = pascal[0].lower() + pascal[1:]
    return [('camelCase', camel), ('PascalCase', pascal), ('snake_case', snake)]


def name_rows(items):
    rows = []
    seen = set()
    for value, note in items:
        for kind, result in names(value):
            if result not in seen:
                seen.add(result)
                rows.append({'payload':result, 'main.text':result, 'kind.text':kind, 'note.text':note})
        if rows:
            break
    return rows


def parse_response(raw, mode):
    try:
        content = json.loads(raw)['choices'][0]['message']['content'].strip()
        items = json.loads(re.sub(r'^\x60\x60\x60(?:json)?\s*|\s*\x60\x60\x60$', '', content, flags=re.I))
        if not isinstance(items, list):
            raise ValueError
        valid = [item for item in items if isinstance(item, dict)
                 and isinstance(item.get('t'), str) and item['t'].strip()]
        if mode == 'var':
            rows = name_rows((item['t'].strip(), str(item.get('st') or '').strip()) for item in valid)
        else:
            rows = []
            for item in valid:
                result = item['t'].strip()
                if rows and result == rows[0]['payload']:
                    continue
                rows.append({'payload': result, 'main.text': result,
                             'kind.text': str(item.get('pos') or item.get('style') or '译文'),
                             'note.text': str(item.get('st') or '').strip()})
                if len(rows) == 2:
                    break
        if rows:
            return rows
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        pass
    raise ValueError('无有效候选')


def respond(text, mode, direction, kind='auto', launch='submit'):
    text = text.strip()
    rows = []
    message = '输入内容后按 ⌘↩ 提交'
    prefill = launch not in ('keyword','submit')
    if prefill:
        action = '生成命名' if mode == 'var' else '翻译'
        message = f'已载入选中文字，按 ⌘↩ {action}' if text else f'未获取到选中文字，输入后按 ⌘↩ {action}'
    elif text:
        try:
            if mode == 'var' and re.fullmatch(r'[_$]*[A-Za-z][A-Za-z0-9]*(?:[ _$.-]+[A-Za-z0-9]+)*[_$]*', text):
                rows = name_rows([(text, '')])
                label = '本地转换'
            elif not all(os.environ.get(k, '').strip() for k in ('modelEndpoint', 'modelName')):
                message = '请在工作流配置中填写模型地址和名称'
            elif not (key := local_key(mode)):
                message = '无法读取本机钥匙串中的模型密钥，请查看工作流说明'
            else:
                if mode != 'var' and kind == 'auto':
                    kind = classify(text)
                rows = parse_response(fetch(request_body(text, mode, direction, kind), key), mode)
                label = 'AI 命名' if mode == 'var' else KINDS[kind]
            if rows:
                message = f'{label} · {len(rows)} 个候选    ↑ ↓ 选择    ↩ 复制    ⌘E 编辑'
        except HTTPError as err:
            message = f'请求失败（HTTP {err.code}），请检查模型配置后重试'
        except (URLError, OSError, TimeoutError):
            message = '连接失败或请求超时，请检查网络后重试'
        except (KeyError, ValueError):
            message = '没有收到有效的候选，请检查模型配置或重试'
    ids = {'source': {'editable': True, 'enabled': True, 'focus': not rows},
           'go': {'enabled': True}, 'copy': {'enabled': bool(rows)},
           'results': {'data': {'type': 'basic', 'src': '{var:entries}'}, 'select': '', 'focus': bool(rows)},
           'status': {'text': message, 'colour': 'systemRedColor' if text and not rows and not prefill else 'secondaryLabelColor'}}
    if mode != 'var':
        ids.update(domain={'enabled': True}, direction={'enabled': True}, kindPicker={'enabled': True},
                   preview={'text': '{var:first}'})
    for idx, item in enumerate(rows, 1):
        item['number.text'] = '⌘' + str(idx)
    variables = {'entries': rows, 'first': rows[0]['payload'] if rows else ''}
    return {'variables': variables, 'update': {'ids': ids}}


def pick(index, entries):
    try:
        rows = json.loads(entries)
        if 0 <= index < len(rows) and rows[index]['payload']:
            return {'variables': {'chosen': rows[index]['payload']}, 'finish': {'args': '{var:chosen}'}}
    except (KeyError, TypeError, ValueError):
        pass
    return {}


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) == 3 and args[0] == '--pick' and args[1].isdigit():
        result = pick(int(args[1]), args[2])
    else:
        result = respond(*args)
    print(json.dumps(result, ensure_ascii=False))
