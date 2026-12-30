"""Local HTTP addresses and offline QR codes for the selected listener."""
import hashlib
import ipaddress
import os
from pathlib import Path
import re
import subprocess
import tempfile

PRIVATE = tuple(map(ipaddress.ip_network, ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16')))


def _host(row):
    addr = row['address'].strip('[]')
    if addr == '*':
        addr = '::' if row.get('family') == 'IPv6' else '0.0.0.0'
    ip = ipaddress.ip_address(addr)
    return getattr(ip,'ipv4_mapped',None) or ip


def local_url(row):
    ip = _host(row)
    if ip.is_unspecified:
        return f"http://{'127.0.0.1' if ip.version == 4 else '[::1]'}:{row['port']}"
    host = str(ip) if ip.version == 4 else f'[{ip}]'
    return f"http://{host}:{row['port']}"


def _interfaces():
    config = subprocess.check_output(['/sbin/ifconfig','-u'],text=True,timeout=2)
    result = {}
    for block in re.split(r'\n(?=\S)',config):
        name = block.partition(':')[0]
        if not re.fullmatch('en[0-9]+',name) or 'status: active' not in block:
            continue
        for addr in re.findall(r'\binet ([0-9.]+) ',block):
            ip = ipaddress.ip_address(addr)
            if any(ip in subnet for subnet in PRIVATE):
                result[ip] = name
    return result


def lan_url(row):
    ip = _host(row)
    if ip.is_loopback:
        raise ValueError('仅本机可访问，请先开启服务的局域网监听')
    if ip.version != 4:
        raise ValueError('未检测到 IPv4 监听，请先确认服务支持局域网 IPv4')
    try:
        interfaces = _interfaces()
    except (OSError,subprocess.SubprocessError):
        raise ValueError('无法读取网络接口，请检查网络后重试')
    if not ip.is_unspecified:
        if ip not in interfaces:
            raise ValueError('此监听地址不属于活动的 Wi-Fi 或有线局域网')
    else:
        if not interfaces:
            raise ValueError('未找到局域网 IPv4 地址，请检查 Wi-Fi 或有线连接')
        if len(interfaces) > 1:
            try:
                route = subprocess.check_output(['/sbin/route','-n','get','default'],text=True,timeout=2)
            except (OSError,subprocess.SubprocessError):
                route = ''
            default = re.search(r'interface: (\S+)',route)
            candidates = [addr for addr,name in interfaces.items() if default and name == default[1]]
            if len(candidates) != 1:
                raise ValueError('检测到多个局域网地址，请确认手机所在的网络')
            ip = candidates[0]
        else:
            ip = next(iter(interfaces))
    return f"http://{ip}:{row['port']}"


def qr_png(url):
    cache = Path(os.getenv('alfred_workflow_cache') or tempfile.gettempdir())/'PortCheckerQR'
    target = cache/(hashlib.sha256(url.encode()).hexdigest()[:16]+'.png')
    try:
        cache.mkdir(mode=0o700,parents=True,exist_ok=True)
        if not target.is_file():
            subprocess.run(['/usr/bin/osascript','-l','JavaScript',str(Path(__file__).with_name('qr.js')),
                            url,str(target)],check=True,capture_output=True,timeout=6)
    except (OSError,subprocess.SubprocessError):
        raise ValueError('二维码生成失败，请使用复制局域网地址')
    return str(target)
