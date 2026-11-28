# SPDX-License-Identifier: GPL-2.0-or-later OR LGPL-3.0-or-later
"""Reference model for per-device reservations, not a Vulkan allocator."""
from dataclasses import dataclass
from threading import Lock
import unittest
from concurrent.futures import ThreadPoolExecutor

U64_MAX = (1 << 64) - 1


def size(value):
    if type(value) is not int or not 0 <= value <= U64_MAX:
        raise ValueError("Expected unsigned 64-bit integer")
    return value


@dataclass(frozen=True)
class Device:
    id: int
    budget: int
    used: int = 0
    compatible: bool = True


@dataclass(frozen=True)
class Reservation:
    token: int
    device_id: int
    bytes: int


class Planner:
    """Serialize accounting; caller must wait for GPU completion before release.

    A snapshot is fixed for this model's lifetime. Tokens are local to one
    planner. There is no persistence, GPU allocation, or cross-device copy.
    """

    def __init__(self, devices):
        self._devices = {}
        for d in devices:
            if type(d.id) is not int or not 0 <= d.id < (1 << 32):
                raise ValueError("Invalid device ID")
            if d.id in self._devices or size(d.used) > size(d.budget):
                raise ValueError("Duplicate ID or invalid budget")
            if type(d.compatible) is not bool:
                raise ValueError("Invalid compatibility flag")
            self._devices[d.id] = d
        self._reserved = dict.fromkeys(self._devices, 0)
        self._live = {}
        self._next = 1
        self._lock = Lock()

    def reserve(self, amount):
        size(amount)
        if not amount:
            raise ValueError("Empty reservation")
        with self._lock:
            candidates = [(d.budget - d.used - self._reserved[d.id], -d.id)
                          for d in self._devices.values() if d.compatible]
            free, negative_id = max(candidates, default=(0, 0))
            if free < amount:
                return None
            device_id = -negative_id
            r = Reservation(self._next, device_id, amount)
            self._next += 1
            self._live[r.token] = r
            self._reserved[device_id] += amount
            return r

    def release(self, reservation):
        with self._lock:
            # Identity prevents foreign, forged and stale handles.
            if (not isinstance(reservation, Reservation)
                    or self._live.get(reservation.token) is not reservation):
                raise ValueError("Unknown reservation")
            del self._live[reservation.token]
            self._reserved[reservation.device_id] -= reservation.bytes

    def available(self):
        with self._lock:
            return {d.id: d.budget - d.used - self._reserved[d.id]
                    for d in self._devices.values() if d.compatible}


class Tests(unittest.TestCase):
    def test_distribution_and_no_pooling(self):
        p = Planner([Device(1, 4), Device(2, 2)])
        self.assertIsNone(p.reserve(5))
        self.assertEqual(p.reserve(4).device_id, 1)
        self.assertEqual(p.reserve(2).device_id, 2)
        self.assertIsNone(p.reserve(1))
        self.assertEqual(p.available(), {1: 0, 2: 0})

    def test_release_and_double_release(self):
        p = Planner([Device(1, 4, 1)])
        r = p.reserve(3)
        p.release(r)
        self.assertEqual(p.available(), {1: 3})
        with self.assertRaises(ValueError):
            p.release(r)
        self.assertEqual(p.available(), {1: 3})
        self.assertNotEqual(p.reserve(3).token, r.token)

    def test_foreign_and_forged_handles(self):
        p, q = (Planner([Device(1, 4)]) for _ in range(2))
        r = p.reserve(2)
        foreign = q.reserve(2)
        for invalid in (foreign, Reservation(r.token, 1, 2)):
            with self.assertRaises(ValueError):
                p.release(invalid)
        self.assertEqual(p.available(), {1: 2})
        p.release(r)

    def test_tie_and_incompatibility(self):
        p = Planner([Device(2, 4), Device(1, 4), Device(3, 9, compatible=False)])
        self.assertEqual(p.reserve(4).device_id, 1)
        self.assertEqual(p.reserve(4).device_id, 2)
        self.assertIsNone(p.reserve(1))

    def test_invalid_inputs(self):
        for devices in ([Device(1, 2, 3)], [Device(1, 2), Device(1, 3)],
                        [Device(-1, 1)], [Device(1, U64_MAX + 1)],
                        [Device(1, -1)], [Device(1, 2, compatible=1)]):
            with self.assertRaises(ValueError):
                Planner(devices)
        p = Planner([Device(1, 4)])
        for amount in (0, -1, True, 1.5, U64_MAX + 1):
            with self.assertRaises(ValueError):
                p.reserve(amount)
        self.assertEqual(p.available(), {1: 4})

    def test_empty_and_u64_boundary(self):
        self.assertIsNone(Planner([]).reserve(1))
        p = Planner([Device(0, U64_MAX)])
        r = p.reserve(U64_MAX)
        self.assertIsNone(p.reserve(1))
        p.release(r)
        self.assertEqual(p.available(), {0: U64_MAX})

    def test_concurrent_reservations(self):
        p = Planner([Device(1, 4), Device(2, 2)])
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(p.reserve, [1] * 64))
            live = [r for r in results if r is not None]
            self.assertEqual(len(live), 6)
            self.assertEqual(len({r.token for r in live}), 6)
            self.assertEqual(p.available(), {1: 0, 2: 0})
            list(pool.map(p.release, live))
        self.assertEqual(p.available(), {1: 4, 2: 2})


if __name__ == "__main__":
    unittest.main()
