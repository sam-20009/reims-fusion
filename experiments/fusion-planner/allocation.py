"""Conservative, deterministic placement of independent compute jobs.
Heap capacity is not free memory: callers must supply explicit budgets.
No GPU execution or memory allocation is performed here.
"""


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
    assignments, unplaced = [], []
    for job in jobs:
        size = job['bytes']
        if type(size) is not int or size <= 0:
            raise ValueError('job bytes must be a positive integer')
        candidates = [i for i in remaining if remaining[i] >= size]
        if not candidates:
            unplaced.append(job)
            continue
        index = min(candidates, key=lambda i: (-remaining[i], i))
        remaining[index] -= size
        assignments.append({'job': job, 'device_index': index})
    return {'status': 'partial' if unplaced else 'planned', 'assignments': assignments,
            'unplaced': unplaced, 'remaining_bytes': remaining}
