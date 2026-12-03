# Fusion foundation — development log

## 2026-11-27

Reviewed AGENTS.md, Cargo.toml, Vulkan lib.rs and device_choice.rs. Upstream selects one physical Vulkan device, with Vulkan 1.2, graphics/compute queue, UUID and swapchain requirements. Its runtime is pinned to metal2vulkan. Multi-device enumeration is already present; multi-device execution is not established.

Added an isolated Rust allocation-selection prototype. It selects a compatible device with sufficient individual capacity, rejects invalid budgets, and breaks ties deterministically. It never treats independent heaps as one contiguous allocation. It is not integrated into the production runtime.

Run the five unit tests independently:
```sh
rustc --edition=2024 --test experiments/fusion-planner/lib.rs -o /tmp/fusion-planner-tests
/tmp/fusion-planner-tests
```

Tests authored; execution not yet verified.

Next gates: inspect runtime device ownership and synchronization, validate both GPUs against the actual runtime requirements, collect per-device budgets, design explicit resource ownership and transfers, and validate guest-visible behavior. Keep upstream single-device operation unchanged until tests and VM boots pass. Do not bypass the upstream kernel memory-integrity guard. CPU instruction compatibility is a separate research problem.

## Cycle 02 — 2026-11-27

Verified commits 411ae48 and 0e5f169; combined commit status returned no checks. Local execution was blocked by missing rustc and unavailable GPU/KVM devices. Added a branch-scoped, five-minute standalone Rust CI job in .github/workflows/fusion-planner.yml (dec45ac). Its result is pending verification; no tests are claimed to pass. No paid runner was requested.

AGENTS.md explicitly requires one VkDevice per VM and runtime-owned GPU memory. Any multi-device execution therefore needs a deliberate architecture change, not a selector tweak. Keep the experiment isolated; no production code, guest ABI, dependency pin or kernel guard was changed. Next: verify CI result, then model reservation/release accounting and explicit ownership before proposing integration.

## Cycle 03 — 2026-11-28

Added `reservations.py` (cc2244e), an isolated Python reference model of per-device accounting. It rejects invalid and duplicate devices, chooses a compatible device with sufficient individual capacity, serializes reservations and releases with a lock, and rejects foreign, forged or already released handles. It uses a fixed budget snapshot and is not a Vulkan allocator. GPU completion must be established by the caller before releasing a resource; this model does not implement GPU fences or cross-device transfers.

Validation: `python3 experiments/fusion-planner/reservations.py -v` on Python 3.13.5, seven tests passed, including 64 concurrent one-unit requests against two simulated devices with capacity four and two. The local tested Git blob SHA `92b73aff68ded63e12a37f46ef592fcce625db64` matches the fetched published blob. No hardware or guest boot was tested. Rust, QEMU, vulkaninfo, KVM and GPU devices were unavailable locally. The combined status returned no statuses and the connector's PR-only workflow query returned no runs for dec45ac; push CI remains unverified.

Next: port the reference invariants to Rust, obtain a verified Rust test run, and collect real Vulkan device capabilities and memory budgets. Keep runtime ownership, the single VkDevice per VM contract, guest ABI, dependency pins and integrity checks unchanged. No merge or paid runner was requested.

## 2026-12-01 — Compute placement CI

Published `allocation.py` (6403462) and `test_allocation.py` (c13be9e). The existing CI only ran the Rust planner and reservation reference model, leaving placement regressions unchecked. Commit e7912a5 adds Python unittest discovery before Rust compilation without removing any existing checks.

Local validation on Python 3.13.5: `python3 -m unittest discover -v -p 'test_*.py'` from the planner directory passed 10 tests; `python3 -m py_compile allocation.py test_allocation.py` passed. Both local Git blob hashes matched the remote files. These tests use simulated device reports. Push CI is not verified; combined status returned no statuses for c13be9e. Rust is unavailable locally and direct Git access failed DNS resolution. The GitHub contents API successfully updated the workflow.

Next: publish and test a Vulkan probe (currently absent on the branch), verify CI results, and connect actual device reports to placement. Acceptance: distinguish missing loader, incompatible driver and enumerated devices; report per-device compute queues and heap capacity without treating capacity as available budget. Physical AMD/NVIDIA execution, Metal and guest boots remain untested. No production runtime or integrity protection changed.


## 2026-12-02 — Placement heuristic regression

A counterexample showed that the previous largest-remaining-device heuristic could strand feasible work: with device budgets 8 and 7 and jobs 7, 6 and 2, placing the 7-byte job on the 8-byte device left the 2-byte job unable to fit after the 6-byte job took the 7-byte device. The total work was feasible (7 on 7; 6+2 on 8), but the planner returned partial.

Changed the heuristic to process jobs largest-first and assign each to the tightest fitting remaining device, with device-index tie-breaking. Output assignments retain input job order. This is a deterministic heuristic, not an optimal bin-packing guarantee. Individual device budgets remain isolated; no VRAM pooling or execution is implied.

Validation: 12 Python placement tests passed locally on Python 3.13. The new regression, split placement, stable output ordering, single-device fallback, no-pooling, capacity clamp, unavailable probe and invalid-input paths passed. Python byte-compilation passed. An initial test invocation exposed a stale imported module in the local test harness; clearing the module cache and rerunning produced the clean 12/12 result. Rust workspace, Vulkan hardware, guest boot and physical AMD/NVIDIA tests were not run. GitHub Actions status is pending verification.

Important discovery: the production Vulkan layer already enumerates physical devices in `crates/reims-vgpu-vulkan/src/os/wsi.rs::seen`, reporting name, type, vendor/device IDs, API/driver versions, graphics+compute queue availability, largest device-local heap, UUID, DRM nodes and PCI address when supported. The runtime deliberately opens one VkDevice per VM. The missing work is richer per-device queue/memory/extension diagnostics and feeding trustworthy budgets into the isolated planner—not a second competing Vulkan enumerator.

Next: extend the existing `Seen` diagnostics without changing device selection or the one-VkDevice-per-VM contract; separately expose per-heap sizes/types and queue-family details, add unit coverage, and verify the affected platform checks. Keep physical budgets distinct from heap capacity and do not infer free memory from heap size.


## 2026-12-02 — CI verification and Vulkan source correction

Verified the push workflow for HEAD `47ee9aca16b0c534c504ddf23535a912164ce230`: GitHub Actions run [46992316568](https://github.com/sam-20009/reims-fusion/actions/runs/46992316568) completed successfully. Job `unit` passed all steps: Python compute-placement unittest discovery, standalone Rust planner compilation/tests with `-D warnings`, and the Python reservation reference model. This confirms the branch's planner CI at that commit; it does not validate the production Vulkan crate, physical GPUs, QEMU, or guest boots.

Correction to the previous backlog wording: a production Vulkan probe is **not absent**. `crates/reims-vgpu-vulkan/src/os/wsi.rs::seen` is already the production physical-device probe. It currently records the largest device-local heap and a boolean indicating whether any queue family supports both graphics and compute. It does not preserve individual heap records, queue-family indices/flags/counts, or a complete per-device extension inventory in `Seen`. The next implementation should enrich this existing probe and its tests, not add a competing probe.

Current remote validation boundary: the workflow above is PASS for the isolated planner only. The Rust Vulkan crate's platform checks, runtime behaviour, physical AMD/NVIDIA enumeration, and guest boots remain NOT TESTED in this execution. No production source was changed.
