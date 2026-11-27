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
