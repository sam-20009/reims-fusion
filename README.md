<div align="center">

REIMS FUSION

GPU / CPU / METAL / MEMORY

Advanced virtualization. Accessible hardware.

Overview • Architecture • Hardware • Roadmap • License

</div>

⸻

Overview

Reims Fusion is an experimental open-source virtualization project focused on expanding the capabilities of accessible and legacy hardware.

Based on the original Reims VGPU architecture, the project explores heterogeneous GPU acceleration, legacy CPU compatibility, Metal graphics translation and distributed graphics memory management through a unified virtualization environment.

Created by a Brazilian student, Reims Fusion follows a simple philosophy:

Innovation should not be limited by the price of hardware.

Rather than requiring increasingly expensive components, Reims Fusion aims to investigate how existing hardware can cooperate to provide better virtualization experiences.

A new approach to virtualization

<div align="center">
<img src="https://raw.githubusercontent.com/steelbrain/reims-vgpu/master/assets/readme/reims-vgpu-macos-x86-desktop.png" width="95%" alt="macOS Tahoe virtualized on Linux">

macOS Tahoe running on the original Reims VGPU architecture.

<img src="https://raw.githubusercontent.com/steelbrain/reims-vgpu/master/assets/readme/reims-vgpu-macos-arm64-desktop.png" width="95%" alt="ARM64 macOS virtualization">

ARM64 macOS virtualization using upstream technology.

</div>

These screenshots demonstrate upstream capabilities and do not represent validated Reims Fusion performance.

Fusion Architecture

Reims Fusion integrates four complementary research areas into a single architecture.

Component	Responsibility
GPU	Heterogeneous graphics processing
CPU	Processor compatibility and virtualization
Metal	Graphics command translation and acceleration
Memory	Distributed graphics resource management

GPU — Heterogeneous Acceleration

Designed to explore cooperation between graphics devices from different manufacturers.

* AMD, NVIDIA and Intel GPU discovery.
* Multiple Vulkan device management.
* Parallel workload scheduling.
* Intelligent GPU selection.
* Cross-device resource synchronization.
* Single-GPU fallback.
* Performance and temperature monitoring.

CPU — Legacy Compatibility

Focused on expanding virtualization capabilities on older processors.

* Hardware-assisted virtualization.
* Dynamic CPU feature detection.
* KVM and WHPX integration.
* Legacy Intel and AMD compatibility.
* AVX2 compatibility research.
* Nested virtualization research.
* Intelligent virtual CPU configuration.

Metal — Graphics Translation

Built around the upstream Metal-to-Vulkan architecture.

* Metal command translation.
* Vulkan shader execution.
* Graphics pipeline optimization.
* Cross-device synchronization.
* macOS graphics acceleration.
* Full HD desktop acceleration.
* Graphics compatibility diagnostics.

Memory — Distributed Resource Management

Designed to investigate efficient graphics memory utilization across multiple physical devices.

* Dynamic VRAM allocation.
* Distributed memory budgets.
* Resource migration.
* Memory pressure monitoring.
* System RAM fallback.
* Allocation failure recovery.
* GPU-specific memory management.

The combined memory capacity represents distributed physical resources, not a single physically unified VRAM device.

⸻

Reference Hardware

<div align="center">

AMD + NVIDIA

<img src="https://www.coolpc.com.tw/home/test/vga2016/ASUS-RX560-4G-FS.jpg" width="44%" alt="Radeon RX 560 reference image">
<img src="https://www.coolpc.com.tw/home/test/vga2016/ASUS-STRIX-GTX750TI-OC-2GD5-FS.jpg" width="44%" alt="GeForce GTX 750 Ti reference image">

Polaris + Maxwell

Illustrative GPU photographs from CoolPC. Board designs may differ from the reference configuration.

</div>

Component	Reference specification
Processor	Intel Core i5-3470
Platform	LGA 1155
System memory	16–32 GB DDR3
GPU 01	AMD Radeon RX 560
GPU 02	NVIDIA GeForce GTX 750 Ti
GPU 01 memory	4 GB GDDR5
GPU 02 memory	2 GB GDDR5
Distributed VRAM capacity	6 GB
Target resolution	1920 × 1080
Target refresh rate	60 Hz

The project investigates software-based GPU cooperation without requiring SLI or CrossFire bridges.

Architecture Diagram

flowchart TD
    A[macOS Virtual Machine] --> B[Reims Fusion]
    B --> C[GPU]
    B --> D[CPU]
    B --> E[Metal]
    B --> F[Memory]
    C --> G[Vulkan Backend]
    E --> G
    D --> H[QEMU / KVM / WHPX]
    F --> I[Resource Manager]
    G --> J[AMD GPU]
    G --> K[NVIDIA GPU]
    I --> J
    I --> K
    I --> L[System RAM]

Proposed architecture, subject to implementation and validation.

Technology Stack

<div align="center">
</div>

The project builds upon:

* QEMU
* KVM
* WHPX
* Vulkan
* Rust
* C
* metal2vulkan
* SDL3
* OpenCore
* Ambrosia

Operating System Targets

Operating system	Development status
macOS Tahoe	Primary target
macOS 27	Experimental research
Linux	Primary host target
Windows	Secondary host target
Mobile operating systems	Emulation research

Reims Fusion aims to explore development environments, graphics applications, mobile emulation and desktop virtualization.

System Requirements

Initial development targets:

* Hardware virtualization support.
* Compatible Vulkan graphics drivers.
* 16 GB of system memory recommended.
* SSD storage recommended.
* Linux or Windows host.
* Compatible PCI Express graphics devices.

Existing upstream kernel and driver requirements remain applicable until alternatives are implemented and validated.

The original Reims VGPU documentation currently specifies Linux 7.2 or later for virtual GPU operation.

Getting Started

Reims Fusion is currently in early development.

Before a public release, the project must complete source integration, hardware compatibility checks, automated builds and functional testing.

Installation scripts and release packages will be made available after validation.

For information about the original implementation, consult the upstream documentation:

* Known issues
* QEMU integration
* API documentation
* Development documentation

Roadmap

Phase 01 — Foundation

* [ ]	Upstream source integration.
* [ ]	Independent visual identity.
* [ ]	Source code audit.
* [ ]	License compliance.
* [ ]	Automated build infrastructure.
* [ ]	Hardware diagnostics.

Phase 02 — GPU and Memory

* [ ]	Multiple Vulkan device discovery.
* [ ]	Heterogeneous workload scheduler.
* [ ]	Distributed memory manager.
* [ ]	Cross-device resource synchronization.
* [ ]	AMD and NVIDIA interoperability.
* [ ]	Automatic fallback mechanisms.

Phase 03 — CPU and Metal

* [ ]	Legacy CPU compatibility research.
* [ ]	Virtual CPU configuration.
* [ ]	Metal-to-Vulkan optimization.
* [ ]	Graphics pipeline validation.
* [ ]	Nested virtualization research.

Phase 04 — Testing and Release

* [ ]	macOS Tahoe validation.
* [ ]	macOS 27 compatibility research.
* [ ]	Mobile emulation experiments.
* [ ]	Performance benchmarks.
* [ ]	Memory integrity tests.
* [ ]	Stability benchmarks.
* [ ]	Installation documentation.
* [ ]	Reims Fusion v0.1 Alpha.

Development Principles

Performance — Make efficient use of available hardware.

Accessibility — Reduce unnecessary hardware requirements.

Stability — Prioritize predictable and reliable operation.

Transparency — Publish reproducible tests and clearly identify experimental features.

Compatibility — Explore solutions across different hardware generations and manufacturers.

Contributing

Contributions, technical discussions, compatibility reports and reproducible benchmarks are welcome.

Please include relevant hardware specifications, host operating system information, GPU driver versions and diagnostic logs when reporting issues.

Acknowledgments

Reims Fusion is an independent derivative of Reims VGPU, originally developed by Steelbrain and its contributors.

The project also acknowledges:

* QEMU and its contributors.
* metal2vulkan.
* Ambrosia.
* OpenCore.
* The Linux and Vulkan communities.
* The broader open-source community.

License

The upstream Reims VGPU source code is distributed under:

GPL-2.0-or-later OR LGPL-3.0-or-later

Original copyright notices, license files and third-party licensing requirements must be preserved.

See LICENSE and LICENSES for further information.

Legal

macOS and Metal are trademarks of Apple Inc.

AMD, NVIDIA and Intel trademarks belong to their respective owners.

Reims Fusion is an independent experimental project and is not affiliated with, sponsored by, or endorsed by these companies.

⸻

<div align="center">

REIMS FUSION

More possibilities. Less limitations.

Built in Brazil. Designed for everyone.

</div>
