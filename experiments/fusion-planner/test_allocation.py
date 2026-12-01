import unittest
from allocation import plan


def device(index, capacity, compute=True):
    return {'index': index, 'memory': {'device_local_heap_bytes': capacity},
            'queue_families': [{'compute': compute}]}


class PlacementTests(unittest.TestCase):
    def setUp(self):
        self.report = {'status': 'devices_reported', 'devices': [device(0, 4), device(1, 2)]}

    def test_split(self):
        result = plan(self.report, {0: 4, 1: 2}, [{'bytes': 4}, {'bytes': 2}])
        self.assertEqual([a['device_index'] for a in result['assignments']], [0, 1])
        self.assertEqual(result['remaining_bytes'], {0: 0, 1: 0})

    def test_no_pooling(self):
        self.assertEqual(plan(self.report, {0: 4, 1: 2}, [{'bytes': 5}])['status'], 'partial')

    def test_single_gpu(self):
        self.assertEqual(plan(self.report, {1: 2}, [{'bytes': 2}])['assignments'][0]['device_index'], 1)

    def test_capacity_clamp(self):
        self.assertEqual(plan(self.report, {0: 99}, [{'bytes': 5}])['status'], 'partial')

    def test_no_compute(self):
        self.report['devices'] = [device(0, 4, False)]
        self.assertEqual(plan(self.report, {0: 4}, [{'bytes': 1}])['status'], 'partial')

    def test_unavailable(self):
        self.assertEqual(plan({'status': 'instance_failed'}, {}, [])['status'], 'unavailable')

    def test_invalid_job(self):
        with self.assertRaises(ValueError):
            plan(self.report, {0: 4}, [{'bytes': -1}])

    def test_duplicate_non_compute_index(self):
        self.report['devices'] = [device(0, 4, False), device(0, 4)]
        with self.assertRaises(ValueError):
            plan(self.report, {0: 4}, [{'bytes': 1}])

    def test_invalid_capacity(self):
        for capacity in (-1, True, 1.5):
            self.report['devices'] = [device(0, capacity)]
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                plan(self.report, {0: 4}, [{'bytes': 1}])

    def test_invalid_index(self):
        for index in (-1, True, '0'):
            self.report['devices'] = [device(index, 4)]
            with self.subTest(index=index), self.assertRaises(ValueError):
                plan(self.report, {}, [])
