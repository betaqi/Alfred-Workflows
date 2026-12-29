import json
import os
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

    def test_automatic_category(self):
        for text, category in [('Promise.all', 'tech'), ('请重试', 'ui'),
                               ('请求', 'word'), ('Please try again.', 'sentence')]:
            self.assertEqual(ai.classify(text), category)

    def test_compact_results(self):
        rows = ai.parse_response(response('Save', ' Save ', 'Save changes', 'Save now'), 't')
        self.assertEqual([row['payload'] for row in rows], ['Save', 'Save changes'])
        rows = ai.parse_response(response('users', 'account'), 'var')
        self.assertEqual([row['payload'] for row in rows], ['users', 'Users'])
