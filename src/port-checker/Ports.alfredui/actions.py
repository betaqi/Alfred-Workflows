#!/usr/bin/python3 -I
import json
import os
import signal
import sys
import time
from os import kill as send
from subprocess import TimeoutExpired

sys.dont_write_bytecode = True
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from listeners import scan, start_token
from network import local_url, lan_url, qr_png

MUTED = 'secondaryLabelColor'
ERROR = 'systemRedColor'


def key(r):
    return f"{r['pid']}:{r['start']}:{r['port']}:{r['uid']}"


def status(text, failed=False):
    return {'text':text, 'colour':ERROR if failed else MUTED}


def listing(rows, message='', failed=False, retain=''):
    entries = []
    for r in rows:
        cwd = r['cwd']
        home = os.path.expanduser('~')
        if cwd.startswith(home+'/'):
            cwd = '~'+cwd[len(home):]
        addr = r['address']+':'+str(r['port'])
        entries.append({'uid':key(r),'payload':key(r),'port.text':str(r['port']),
                        'project.text':r['project'] or '—','process.text':r['name'],
                        'pid.text':str(r['pid']),'details':addr+'    '+(cwd or '工作目录不可用')})
    data = {'type':'basic','src':'{var:entries}', 'filter':{'type':'basic',
            'args':['port.text','project.text','process.text','pid.text'],'match':'{value:search.text}'}}
    return {'variables':{'entries':entries,'pending':''},'update':{'ids':{
        'results':{'data':data,'select':retain},
        'count':{'text':f'共 {len(rows)} 条 TCP 监听'},
        'status':status(message or '↑ ↓ 选择    ·    仅预览 HTTP 服务',failed)}}}


def share(url):
    close={'type':'json','src':{'sheet':{'close':'share'}}}
    view=dict(type='view',layout='inline',direction='vertical',padding=20,spacing=12,components=[
        dict(type='label',text='手机扫码预览',font={'size':18},textalign='centre'),
        dict(type='imageview',image={'type':'file','src':qr_png(url)},
             constraints={'position':'centre','size':{'width':224,'height':224}}),
        dict(type='label',text=url,selectable=True,textalign='centre'),
        dict(type='label',text='手机和电脑需在同一局域网，服务需支持 HTTP',colour=MUTED,textalign='centre'),
        dict(type='button',text='完成',constraints={'position':'centre'},
             events=[dict(triggers='actioned',action=close)])])
    return {'sheet':{'id':'share','root':view}}


def confirm(r, ports):
    cancel = {'type':'json','src':{'sheet':{'close':'confirm'},'variables':{'pending':''}}}
    stop = {'type':'script','src':'actions.py','args':['stop','{var:pending}']}
    def button(text, action):
        return dict(type='button',text=text,events=[dict(triggers='actioned',action=action)])
    view = dict(type='view',layout='inline',direction='vertical',padding=22,spacing=12,components=[
        dict(type='label',text='确认结束这个进程？',font={'size':19}),
        dict(type='label',text='{var:target}',font={'size':15},linebreak='truncatemiddle',
             constraints={'size':{'width':380}}),
        dict(type='label',text='{var:affected}',linebreak='wordwrap',constraints={'size':{'width':380}}),
        dict(type='label',text='将请求整个进程退出。该进程的所有服务都会受影响。',colour=MUTED),
        dict(type='view',layout='inline',direction='horizontal',spacing=12,
             constraints={'position':'right','stretch':'none','insets':{'top':4}},
             components=[button('取消',cancel), button('确认结束',stop)])])
    return {'variables':{'pending':key(r)+'|'+ports,'target':f"{r['project'] or r['name']}  ·  {r['name']}  ·  PID {r['pid']}",
                         'affected':'监听端口  '+ports},
            'sheet':{'id':'confirm','root':view}}


def run(operation, value=''):
    try:
        rows = scan()
        if operation=='refresh':
            return listing(rows,retain=value or '')
        token,_,approved = (value or '').partition('|')
        r = next((r for r in rows if key(r)==token),None)
        if not r:
            return listing(rows,'未选中有效服务或监听状态已变化，请重新选择',True)
        if operation in ('web','local','lan','qr'):
            try:
                url=lan_url(r) if operation in ('lan','qr') else local_url(r)
                if operation=='qr':
                    return share(url)
            except ValueError as e:
                return {'update':{'ids':{'status':status(str(e),True)}}}
            return {'finish':{'args':url,'variables':{'portAction':'web' if operation=='web' else 'copy'}}}
        pid = r['pid']
        if (pid <= 1 or r['uid']!=os.getuid() or not r['start'] or
                r['name'].lower().startswith(('alfred','launchd','loginwindow'))):
            return listing(rows,'此进程仅供查看，未执行结束操作',True,token)
        ports = ', '.join(str(item['port']) for item in rows if item['pid']==pid)
        if operation=='ask':
            return confirm(r,ports)
        if operation!='stop' or approved!=ports or start_token(pid)!=r['start']:
            return listing(rows,'进程或端口已变化，已取消操作',True)
        send(pid,signal.SIGTERM)
        time.sleep(0.2)
        rows = scan()
        if any(item['port']==r['port'] for item in rows):
            return listing(rows,'已请求退出，端口仍在监听。稍后按 ⌘R 刷新。')
        return listing(rows,f"端口 {r['port']} 已释放")
    except (OSError, TimeoutExpired, ValueError):
        return listing([],'无法完成操作，请检查进程状态并按 ⌘R 刷新',True)


def act(operation, value=''):
    result = run(operation,value)
    if operation=='stop':
        result['sheet']={'close':'confirm'}
    return result


if __name__=='__main__':
    print(json.dumps(act(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else ''),ensure_ascii=False))
