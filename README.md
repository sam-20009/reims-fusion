<div align="center">

# Reims Fusion

### GPU · CPU · Metal · Memory

**Advanced virtualization. Accessible hardware.**

![Status](https://img.shields.io/badge/Status-Experimental-6366F1?style=for-the-badge)
![Rust](https://img.shields.io/badge/Rust-18181B?style=for-the-badge&logo=rust)
![Vulkan](https://img.shields.io/badge/Vulkan-AC162C?style=for-the-badge&logo=vulkan)

[Overview](#overview) · [Architecture](#architecture) · [Hardware](#reference-hardware) · [Roadmap](#roadmap) · [License](#license)

</div>

## Overview

Reims Fusion is an experimental virtualization project created by a Brazilian student and inspired by [Reims VGPU](https://github.com/steelbrain/reims-vgpu). Its goal is to investigate graphics acceleration and virtualization on affordable, legacy hardware.

> Innovation should not be limited by the price of hardware.

## macOS virtualization

![macOS Tahoe on Linux](https://raw.githubusercontent.com/steelbrain/reims-vgpu/master/assets/readme/reims-vgpu-macos-x86-desktop.png)

*Upstream Reims VGPU: x86-64 macOS Tahoe guest on Linux.*

![ARM64 macOS Tahoe](https://raw.githubusercontent.com/steelbrain/reims-vgpu/master/assets/readme/reims-vgpu-macos-arm64-desktop.png)

*Upstream Reims VGPU: ARM64 macOS Tahoe guest on Apple Silicon.*

These are upstream demonstrations, not Fusion test results.

## Architecture

| Module | Research objective |
| --- | --- |
| GPU | Heterogeneous AMD and NVIDIA workload scheduling |
| CPU | Legacy processor compatibility and nested virtualization |
| Metal | Metal-to-Vulkan graphics translation and optimization |
| Memory | Distributed VRAM budgets, resource migration and fallback |

```mermaid
flowchart TD
    A[macOS guest] --> B[Reims Fusion]
    B --> C[GPU scheduler]
    B --> D[CPU virtualization]
    B --> E[Metal translation]
    B --> F[Memory manager]
    C --> G[Vulkan]
    E --> G
    D --> H[QEMU / KVM / WHPX]
    G --> I[AMD GPU]
    G --> J[NVIDIA GPU]
    F --> I
    F --> J
    F --> K[System RAM]
```

*Proposed architecture. Fusion-specific features are not yet validated.*

## Reference hardware

<div align="center">

![AMD](https://img.shields.io/badge/Radeon_RX_560-4GB-ED1C24?style=for-the-badge&logo=amd)
![NVIDIA](https://img.shields.io/badge/GeForce_GTX_750_Ti-2GB-76B900?style=for-the-badge&logo=nvidia)

</div>

| Component | Target |
| --- | --- |
| CPU | Intel Core i5-3470 |
| Platform | LGA 1155 |
| RAM | 16–32 GB DDR3 |
| GPU 1 | Radeon RX 560, 4 GB |
| GPU 2 | GeForce GTX 750 Ti, 2 GB |
| Physical VRAM total | 6 GB across two devices |
| Display | 1920 × 1080, 60 Hz |

Distributed memory is not equivalent to a single 6 GB VRAM device. Multi-GPU scheduling and legacy GPU driver compatibility require testing. GPU acceleration does not supply missing CPU instructions such as AVX2.

## Technology stack

![QEMU](https://img.shields.io/badge/QEMU-FF6600?style=flat-square&logo=qemu)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black)
![Apple](https://img.shields.io/badge/macOS-18181B?style=flat-square&logo=apple)

QEMU, KVM, WHPX, Vulkan, Rust, C, metal2vulkan, SDL3, OpenCore and Ambrosia.

## Compatibility and getting started

Fusion-specific installation packages are not yet validated. Existing upstream requirements still apply, including Linux 7.2 or later for its virtual GPU. Consult the [original installation instructions](https://github.com/steelbrain/reims-vgpu#install-reims-ctl) and [known issues](docs/known-issues.md). Do not assume the reference hardware is supported.

## Roadmap

- [ ] Audit upstream code and dependencies.
- [ ] Implement hardware diagnostics and multi-device discovery.
- [ ] Prototype heterogeneous GPU scheduling.
- [ ] Prototype distributed memory management.
- [ ] Investigate legacy CPU and nested virtualization compatibility.
- [ ] Validate Metal acceleration and macOS Tahoe.
- [ ] Investigate macOS 27 and mobile emulation.
- [ ] Publish reproducible benchmarks and alpha releases.

## Documentation

- [QEMU integration](docs/qemu.md)
- [API reference](docs/api.md)
- [Development guide](docs/development.md)
- [Known issues](docs/known-issues.md)

## Contributing

Technical contributions, compatibility reports and reproducible benchmarks are welcome.

## Acknowledgments

Reims Fusion is based on [Reims VGPU](https://github.com/steelbrain/reims-vgpu) by Steelbrain and its contributors. Thanks to the QEMU, Vulkan, Linux, metal2vulkan, OpenCore and Ambrosia communities.

## License

Upstream Reims VGPU is licensed under GPL-2.0-or-later OR LGPL-3.0-or-later. Original copyright notices and third-party license requirements remain applicable. See [LICENSE](LICENSE).

Reims Fusion is independent and is not endorsed by Apple, AMD, NVIDIA or Intel.

---

<div align="center">

**More possibilities. Fewer limitations.**

*Built in Brazil. Designed for everyone.*

</div>
