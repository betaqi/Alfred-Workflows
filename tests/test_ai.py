from io import BytesIO
import json
import os
import subprocess
import unittest
from unittest.mock import patch

from src import ai_common as ai


def response(*values):
    content = json.dumps([{'t': value} for value in values])
    return json.dumps({'choices': [{'message': {'content': content}}]})


@patch.dict(os.environ, {}, clear=True)
class AITests(unittest.TestCase):
    @patch.object(ai, 'fetch', side_effect=AssertionError('Unexpected request'))
    def test_selection_only_prefills(self, fetch):
        for mode in ('var', 't', 'tt', 'td'):
            state = ai.respond('用户列表', mode, 'auto', launch='selection')
            self.assertFalse(state['variables']['entries'])
            self.assertIn('⌘↩', state['update']['ids']['status']['text'])
        fetch.assert_not_called()

    def test_offline_names(self):
        result = ai.respond('user_info', 'var', 'auto')
        rows = result['variables']['entries']
        self.assertEqual([row['payload'] for row in rows], ['userInfo', 'UserInfo', 'user_info'])
        self.assertEqual(ai.pick(2, json.dumps(rows))['variables']['chosen'], 'user_info')
        self.assertEqual(ai.pick(3, json.dumps(rows)), {})

    def test_empty_configuration(self):
        for mode in ('var', 't'):
            state = ai.respond('接口超时', mode, 'auto')
            self.assertIn('模型', state['update']['ids']['status']['text'])
            self.assertFalse(state['update']['ids']['copy']['enabled'])

    @patch.dict(os.environ, modelEndpoint='https://example.invalid/chat/completions', modelName='mock')
    @patch.object(ai, 'urlopen')
    @patch('subprocess.run')
    def test_keychain_request(self, lookup, send):
        dummy_key = 'test-only-value'
        lookup.return_value = subprocess.CompletedProcess([], 0, stdout=(dummy_key + '\n').encode())
        for mode in ('t', 'tt', 'td', 'var'):
            with self.subTest(mode=mode):
                send.return_value = BytesIO(response('user_list').encode())
                state = ai.respond('用户列表', mode, 'auto')
                service = 'com.sunzsh.varname' if mode == 'var' else 'com.user.aitranslate'
                self.assertEqual(lookup.call_args.args[0], [
                    '/usr/bin/security', 'find-generic-password', '-s', service, '-a', 'modelKey',
                    '-w', os.path.expanduser('~/Library/Keychains/login.keychain-db')])
                req = send.call_args.args[0]
                self.assertEqual(req.get_header('Authorization'), 'Bearer ' + dummy_key)
                self.assertNotIn(dummy_key.encode(), req.data)
                self.assertNotIn(dummy_key, str(state))
                self.assertTrue(state['variables']['entries'])

    @patch.dict(os.environ, modelEndpoint='https://example.invalid/', modelName='mock', modelKey='old-setting')
    @patch.object(ai, 'urlopen')
    @patch('subprocess.run')
    def test_keychain_unavailable(self, lookup, send):
        lookup.side_effect = [subprocess.CompletedProcess([], 44, stdout=b''),
                              subprocess.TimeoutExpired('security', 10), OSError()]
        for mode in ('var', 't', 'tt'):
            state = ai.respond('接口超时', mode, 'auto')
            self.assertIn('钥匙串', state['update']['ids']['status']['text'])
            self.assertFalse(state['update']['ids']['copy']['enabled'])
        send.assert_not_called()

    @patch.dict(os.environ, modelEndpoint='https://example.invalid/', modelName='mock')
    @patch.object(ai, 'urlopen')
    @patch('subprocess.run')
    def test_no_keychain_access_for_local_actions(self, lookup, send):
        ai.respond('用户列表', 't', 'auto', launch='selection')
        ai.respond('user_list', 'var', 'auto')
        ai.respond('', 'tt', 'auto')
        lookup.assert_not_called()
        send.assert_not_called()

    def test_automatic_category(self):
        for text, category in [('Promise.all', 'tech'), ('请重试', 'ui'),
                               ('请求', 'word'), ('Please try again.', 'sentence')]:
            self.assertEqual(ai.classify(text), category)

    def test_compact_results(self):
        rows = ai.parse_response(response('Save', ' Save ', 'Save changes', 'Save now'), 't')
        self.assertEqual([row['payload'] for row in rows], ['Save', 'Save changes'])
        rows = ai.parse_response(response('users', 'account'), 'var')
        self.assertEqual([row['payload'] for row in rows], ['users', 'Users'])
