import base64
from datetime import datetime
import json
import re
import time
from urllib.parse import quote, unquote


def detect(text):
    value = text.strip()
    if value.startswith(('{', '[')):
        return 'json'
    if re.fullmatch(r'[0-9]{10}([0-9]{3})?|[0-9]{4}-[0-9]{2}-[0-9]{2}([ Tt].*)?', value):
        return 'time'
    if re.fullmatch(r'#[0-9a-f]+|rgba?\(.*\)', value, re.I):
        return 'color'
    if re.search(r'%[0-9a-fA-F]{2}', value):
        return 'url_decode'


def _time(text):
    try:
        if re.fullmatch(r'[0-9]{10}([0-9]{3})?', text):
            ms = len(text) == 13
            value = datetime.fromtimestamp(int(text) / 1000 if ms else int(text))
            return value.isoformat(' ', timespec='milliseconds' if ms else 'seconds')
        if text:
            date = datetime.fromisoformat(text.replace('Z', '+00:00'))
            stamp = round(date.timestamp() * 1000)
        else:
            stamp = time.time_ns() // 1000000
        return f'秒：{stamp // 1000}\n毫秒：{stamp}'
    except (ValueError, OverflowError, OSError):
        raise ValueError('请输入 10 位或 13 位时间戳，或 YYYY-MM-DD HH:MM:SS 格式的日期时间') from None


def _color(text):
    if re.fullmatch(r'#(?:[0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})', text, re.I):
        hx = text[1:]
        if len(hx) == 3:
            hx = ''.join(ch * 2 for ch in hx)
        r, g, b, *alpha = bytes.fromhex(hx)
        if alpha:
            return f'rgba({r}, {g}, {b}, {round(alpha[0] / 255, 3)})'
        return f'rgb({r}, {g}, {b})'
    match = re.fullmatch(r'(rgba?)\(\s*([0-9]{1,3})\s*,\s*([0-9]{1,3})\s*,\s*([0-9]{1,3})'
                         r'(?:\s*,\s*(0|1|0?\.[0-9]+|1\.0+))?\s*\)', text, re.I)
    if match:
        name, r, g, b, alpha = match.groups()
        values = [int(r), int(g), int(b)]
        if max(values) <= 255 and (alpha is not None) == (name.lower() == 'rgba'):
            if alpha is not None:
                values.append(int(float(alpha) * 255 + 0.5))
            return '#' + bytes(values).hex().upper()
    raise ValueError('请输入 #RGB、#RRGGBB、#RRGGBBAA、rgb() 或 rgba() 颜色值')


def _json(text):
    try:
        # Validate first, then format tokens without rounding numbers or dropping duplicate keys.
        json.loads(text, parse_int=str, parse_float=str)
        depth = 0
        output = []
        for match in re.finditer(r'"(?:[^"\\]|\\.)*"|\{\s*\}|\[\s*\]|[{}\[\],:]|[^\s{}\[\],:"]+', text):
            token = match[0]
            if token in ('NaN', 'Infinity', '-Infinity'):
                raise json.JSONDecodeError('Invalid number', text, match.start())
            if token in ('}', ']'):
                depth -= 1
                output.append('\n' + '  ' * depth)
            if len(token) > 1 and token[0] in '[{':
                token = token[0] + token[-1]
            output.append(': ' if token == ':' else token)
            if token in ('[', '{'):
                depth += 1
            if token in ('[', '{', ','):
                output.append('\n' + '  ' * depth)
        return ''.join(output)
    except json.JSONDecodeError as err:
        raise ValueError(f'JSON 格式错误，第 {err.lineno} 行第 {err.colno} 列') from None
    except RecursionError:
        raise ValueError('JSON 嵌套过深') from None


def transform(op, text):
    if op == 'url_encode':
        return quote(text, safe="~!*'()-._")
    if op == 'url_decode':
        if not re.search(r'%(?![0-9a-fA-F]{2})', text):
            try:
                return unquote(text, errors='strict')
            except UnicodeDecodeError:
                pass
        raise ValueError('URL 百分号编码或 UTF-8 格式有误')
    if op == 'b64_encode':
        return base64.b64encode(text.encode()).decode('ascii')
    if op == 'b64_decode':
        try:
            return base64.b64decode(''.join(text.split()), validate=True).decode()
        except ValueError:
            raise ValueError('请输入有效的 UTF-8 文本 Base64 编码') from None
    if op == 'time':
        return _time(text.strip())
    if op == 'color':
        return _color(text.strip())
    if op == 'json':
        return _json(text)
    raise ValueError('请选择转换操作')
