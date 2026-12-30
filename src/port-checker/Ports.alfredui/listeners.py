"""Local macOS TCP listeners. No process arguments or environment are read."""
import ctypes
import os
import struct
import subprocess

_pidinfo = ctypes.CDLL('/usr/lib/libproc.dylib').proc_pidinfo
_pidinfo.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int)
# macOS sys/proc_info.h: proc_bsdinfo ends with start seconds and microseconds.
_BSD = struct.Struct('=12I16s32s6I2Q')
_RANK = {'*': 0, '127.0.0.1': 1, '[::1]': 2}


def start_token(pid):
    buf = ctypes.create_string_buffer(_BSD.size)
    if _pidinfo(pid, 3, 0, buf, len(buf)) != len(buf):  # PROC_PIDTBSDINFO
        return ''
    fields = _BSD.unpack(buf)
    sec, usec = fields[-2:]
    return f'{sec}.{usec:06d}' if fields[3] == pid and sec else ''


def _cwd(pid):
    # PROC_PIDVNODEPATHINFO returns two vnode_info_path structs, cwd first.
    # Each ends with char vip_path[MAXPATHLEN] (1024 bytes).
    buf = ctypes.create_string_buffer(4096)
    size = _pidinfo(pid, 9, 0, buf, len(buf))
    if size < 2048 or size > len(buf):
        return ''
    path = buf.raw[size//2-1024:size//2].split(b'\0', 1)[0].decode('utf-8', 'replace')
    return path if path.startswith('/') else ''


def _lsof():
    args = ['/usr/sbin/lsof', '-nP', '-iTCP', '-sTCP:LISTEN', '-F0pcutn']
    result = subprocess.run(args, capture_output=True, timeout=4)
    if result.returncode and not (result.returncode == 1 and not result.stderr):
        raise OSError('无法读取本机监听端口')
    return result.stdout


def scan():
    rows = {}
    process = None
    for record in _lsof().decode('utf-8', 'replace').split('\0\n'):
        fields = {v[0]: v[1:] for v in record.split('\0') if v}
        if 'p' in fields:
            pid = int(fields['p'])
            cwd = _cwd(pid)
            process = dict(pid=pid, uid=int(fields.get('u', -1)), name=fields.get('c', ''),
                           cwd=cwd, project=os.path.basename(cwd), start=start_token(pid))
        elif process and 'n' in fields:
            address, _, port = fields['n'].rpartition(':')
            if not address or not port.isdecimal():
                continue
            key = (int(port), pid)
            row = dict(process, port=int(port), address=address)
            if fields.get('t') in ('IPv4','IPv6'):
                row['family'] = fields['t']
            if key not in rows or rank(row) < rank(rows[key]):
                rows[key] = row
    return [rows[key] for key in sorted(rows)]


def rank(row):
    return _RANK.get(row['address'], 3), row.get('family') == 'IPv6'
