import sys
from pathlib import Path
import os
import unittest
import signal
from unittest.mock import patch

PANEL = Path(__file__).resolve().parents[1]/'src'/'port-checker/Ports.alfredui'
sys.path.insert(0, str(PANEL))
import actions


def fixture(port=5173,pid=53000,**extra):
    return dict(dict(port=port,pid=pid,uid=os.getuid(),name='node',project='前端项目',
                     address='*',cwd='/tmp/前端项目',start='11.510042'),**extra)


class ActionTests(unittest.TestCase):
    def setUp(self):
        self.row = fixture()
        self.key = actions.key(self.row)
        self.rows=[self.row,fixture(5174),fixture(9988,54000)]
        for attr,val in [('scan',self.rows),('start_token',self.row['start']),('send',None)]:
            p=patch.object(actions,attr,return_value=val)
            setattr(self,attr,p.start())
            self.addCleanup(p.stop)

    def ask(self):
        dialog=actions.act('ask',self.key)
        self.send.assert_not_called()
        self.assertEqual(dialog['sheet']['id'],'confirm')
        self.assertIn('5174',str(dialog['variables']))
        return dialog['variables']['pending']

    def test_preview(self):
        self.assertEqual(actions.act('web',self.key)['finish']['args'],'http://127.0.0.1:5173')
        self.row['address']='[::1]'
        self.assertEqual(actions.act('web',self.key)['finish']['args'],'http://[::1]:5173')
        self.send.assert_not_called()

    def test_urls_and_qr(self):
        url='http://192.168.1.2:5173'
        copy=actions.act('local',self.key)['finish']
        self.assertEqual(copy,{'args':'http://127.0.0.1:5173','variables':{'portAction':'copy'}})
        self.assertEqual(actions.act('web',self.key)['finish']['variables']['portAction'],'web')
        with patch('actions.lan_url',return_value=url),patch('actions.qr_png',return_value='/tmp/example.png') as qr:
            self.assertEqual(actions.act('lan',self.key)['finish']['args'],url)
            sheet=actions.act('qr',self.key)['sheet']
            self.assertEqual(sheet['root']['direction'],'vertical')
            self.assertIn(url,str(sheet))
            qr.assert_called_once_with(url)
        self.row['address']='127.0.0.1'
        for op in ('lan','qr'):
            result=actions.act(op,self.key)
            self.assertNotIn('finish',result)
            self.assertIn('仅本机', result['update']['ids']['status']['text'])
        self.send.assert_not_called()

    def test_confirm(self):
        token=self.ask()
        self.scan.side_effect=[self.rows,[]]
        result=actions.act('stop',token)
        self.send.assert_called_once_with(53000,signal.SIGTERM)
        self.assertEqual(result['sheet']['close'],'confirm')
        self.assertIn('释放',str(result))

    def test_confirmation_layout(self):
        sheet=actions.act('ask',self.key)['sheet']['root']
        self.assertEqual((sheet['layout'],sheet.get('direction')),('inline','vertical'))
        self.assertGreater(sheet['spacing'],0)
        title,target,ports,warning,buttons=sheet['components']
        self.assertEqual([c['type'] for c in (title,target,ports,warning)],['label']*4)
        self.assertEqual((buttons['layout'],buttons['direction']),('inline','horizontal'))
        cancel,stop=[b['events'][0]['action'] for b in buttons['components']]
        self.assertEqual(cancel['src']['sheet'],{'close':'confirm'})
        self.assertEqual(stop['args'],['stop','{var:pending}'])
        self.send.assert_not_called()

    def test_deny(self):
        token=self.ask()
        for replacement in [[],[fixture(start='22.200000')],[fixture(uid=1234567)],self.rows+[fixture(9000)],
                            [fixture(port=5174)], [fixture(pid=55555)]]:
            self.scan.return_value=replacement
            actions.act('stop',token)
        self.scan.return_value=self.rows
        self.start_token.return_value='100.000000'
        actions.act('stop',token)
        self.send.assert_not_called()

    def test_no_selection(self):
        for key in ['',None,'bad','0']:
            for what in ['web','local','lan','qr','ask','stop']:
                result=actions.act(what,key)
                self.assertNotIn('finish',result)
                self.assertNotIn('root',result.get('sheet',{}))
        self.send.assert_not_called()

    def test_not_owned(self):
        for row in [fixture(uid=os.getuid()+1),fixture(start=''),fixture(pid=1),fixture(name='Alfred')]:
            self.scan.return_value=[row]
            self.assertNotIn('sheet',actions.act('ask',actions.key(row)))
        self.send.assert_not_called()
