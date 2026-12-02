# SPDX-License-Identifier: GPL-2.0-or-later OR LGPL-3.0-or-later
"""Conservative placement of independent jobs; heap capacity is not free memory."""


def plan(probe_result, budgets, jobs):
    if probe_result.get('status') != 'devices_reported':
        return {'status': 'unavailable', 'assignments': [], 'unplaced': list(jobs)}
    remaining = {}
    seen = set()
    for device in probe_result['devices']:
        index = device['index']
        if type(index) is not int or index < 0:
            raise ValueError('device index must be a nonnegative integer')
        if index in seen:
            raise ValueError('duplicate compute device index')
        seen.add(index)
        budget = budgets.get(index, 0)
        if type(budget) is not int or budget < 0:
            raise ValueError('budget must be a nonnegative integer')
        if any(q['compute'] for q in device['queue_families']):
            capacity = device['memory']['device_local_heap_bytes']
            if type(capacity) is not int or capacity < 0:
                raise ValueError('heap capacity must be a nonnegative integer')
            remaining[index] = min(budget, capacity)

    # Place largest jobs first, then use the tightest fitting device. This
    # avoids consuming a large device for work that fits a smaller device.
    indexed_jobs = list(enumerate(jobs))
    for _, job in indexed_jobs:
        size = job['bytes']
        if type(size) is not int or size <= 0:
            raise ValueError('job bytes must be a positive integer')
    indexed_jobs.sort(key=lambda pair: (-pair[1]['bytes'], pair[0]))

    placed = {}
    unplaced = []
    for original_index, job in indexed_jobs:
        size = job['bytes']
        candidates = [i for i in remaining if remaining[i] >= size]
        if not candidates:
            unplaced.append((original_index, job))
            continue
        index = min(candidates, key=lambda i: (remaining[i], i))
        remaining[index] -= size
        placed[original_index] = {'job': job, 'device_index': index}

    assignments = [placed[i] for i in sorted(placed)]
    unplaced = [job for _, job in sorted(unplaced)]
    return {'status': 'partial' if unplaced else 'planned', 'assignments': assignments,
            'unplaced': unplaced, 'remaining_bytes': remaining}
