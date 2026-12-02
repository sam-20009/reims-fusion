import unittest
from allocation import plan


def device(index, capacity, compute=True):
    return {'index': index, 'memory': {'device_local_heap_bytes': capacity},
            'queue_families': [{'compute': compute}]}


class PlacementTests(unittest.TestCase):
    def setUp(self):
        self.report = {'status': 'devices_reported', 'devices': [device(0, 8), device(1, 7)]}

    def test_split(self):
        result = plan(self.report, {0: 8, 1: 7}, [{'bytes': 6}, {'bytes': 4}])
        self.assertEqual([a['device_index'] for a in result['assignments']], [1, 0])
        self.assertEqual(result['remaining_bytes'], {0: 4, 1: 1})

    def test_best_fit_avoids_stranding_later_job(self):
        jobs = [{'bytes': 7}, {'bytes': 6}, {'bytes': 2}]
        result = plan(self.report, {0: 8, 1: 7}, jobs)
        self.assertEqual([a['device_index'] for a in result['assignments']], [1, 0, 0])
        self.assertEqual(result['status'], 'planned')
        self.assertEqual(result['remaining_bytes'], {0: 0, 1: 0})

    def test_output_order_matches_input(self):
        jobs = [{'bytes': 2}, {'bytes': 7}, {'bytes': 6}]
        result = plan(self.report, {0: 8, 1: 7}, jobs)
        self.assertEqual([a['job'] for a in result['assignments']], jobs)

    def test_no_pooling(self):
        self.assertEqual(plan(self.report, {0: 8, 1: 7}, [{'bytes': 9}])['status'], 'partial')

    def test_single_gpu(self):
        self.assertEqual(plan(self.report, {1: 7}, [{'bytes': 7}])['assignments'][0]['device_index'], 1)

    def test_capacity_clamp(self):
        self.assertEqual(plan(self.report, {0: 99}, [{'bytes': 9}])['status'], 'partial')

    def test_no_compute(self):
        self.report['devices'] = [device(0, 8, False)]
        self.assertEqual(plan(self.report, {0: 8}, [{'bytes': 1}])['status'], 'partial')

    def test_unavailable(self):
        self.assertEqual(plan({'status': 'instance_failed'}, {}, [])['status'], 'unavailable')

    def test_invalid_job(self):
        with self.assertRaises(ValueError):
            plan(self.report, {0: 8}, [{'bytes': -1}])

    def test_duplicate_non_compute_index(self):
        self.report['devices'] = [device(0, 8, False), device(0, 8)]
        with self.assertRaises(ValueError):
            plan(self.report, {0: 8}, [{'bytes': 1}])

    def test_invalid_capacity(self):
        for capacity in (-1, True, 1.5):
            self.report['devices'] = [device(0, capacity)]
            with self.subTest(capacity=capacity), self.assertRaises(ValueError):
                plan(self.report, {0: 8}, [{'bytes': 1}])

    def test_invalid_index(self):
        for index in (-1, True, '0'):
            self.report['devices'] = [device(index, 8)]
            with self.subTest(index=index), self.assertRaises(ValueError):
                plan(self.report, {}, [])
