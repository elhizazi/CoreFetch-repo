import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'site'))
import pending_lists as P

PAGE = '<script type="application/json" id="cfPendingData">{"generatedAt":"t","apps":[]}</script>'


class PendingListTests(unittest.TestCase):
    def state(self):
        return {'githubDocs': {'queue': ['a/new', 'A/Done', 'bad slug']},
                'repos': {
                    '1': {'state': 'no_release_apk', 'repo': {'name': 'o/noapk', 'topics': ['Shizuku'], 'githubStars': 5, 'description': ' hi  there '}},
                    '2': {'state': 'no_release_apk', 'repo': {'name': 'o/other', 'topics': ['x']}},
                    '3': {'state': 'no_release_apk', 'repo': {'name': 'o/Published', 'topics': ['shizuku']}},
                    '4': {'state': 'indexed', 'repo': {'name': 'a/done'}}}}

    def test_lists(self):
        lists = P.build(self.state(), [{'repository': 'o/published'}])
        self.assertEqual(lists['queueApps'], [])
        self.assertEqual(lists['noApkApps'], [])
        P.SHOW_QUEUE = True
        try:
            lists = P.build(self.state(), [{'repository': 'o/published'}])
        finally:
            P.SHOW_QUEUE = False
        self.assertEqual([r['repository'] for r in lists['queueApps']], ['a/new'])
        P.SHOW_NO_APK = True
        P.SHOW_QUEUE = True
        try:
            lists = P.build(self.state(), [{'repository': 'o/published'}])
        finally:
            P.SHOW_NO_APK = False
            P.SHOW_QUEUE = False
        self.assertEqual([r['repository'] for r in lists['noApkApps']], ['o/noapk'])
        self.assertEqual(lists['noApkApps'][0]['shortDescription'], 'hi there')

    def test_page_keeps_existing_payload(self):
        out = P.augment(PAGE, {'queueApps': [{'name': '<b>'}], 'noApkApps': []})
        self.assertNotIn('<b>', out)
        self.assertIn('"generatedAt":"t"', out)
        self.assertIn('queueApps', out)

    def test_empty_slot_is_left_alone(self):
        empty = '<script type="application/json" id="cfPendingData"></script>'
        self.assertEqual(P.augment(empty, {'queueApps': []}), empty)


if __name__ == '__main__':
    unittest.main()
