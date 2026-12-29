import unittest
from apnea import classify, labels


class TestBaseline(unittest.TestCase):
    def test_threshold(self):
        self.assertEqual(classify([97]*54 + [94]*6), (97, 94, 1))
        self.assertEqual(classify([97]*54 + [95]*6)[2], 0)

    def test_missing(self):
        self.assertIsNone(classify([97]*53 + [0]*7))
        self.assertIsNone(classify([97]*59))
        self.assertEqual(classify([97]*54 + [0]*6), (97, 97, 0))

    def test_annotations(self):
        self.assertEqual(list(labels(bytes.fromhex('0004 00ec00007017 0020 0000'))), [0, 1])
