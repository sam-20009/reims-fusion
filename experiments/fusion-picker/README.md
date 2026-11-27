# Fusion OS Picker (experimental)

Host-side launcher, not UEFI firmware. Debian: install Python 3, python3-tk and libvirt client tools using your distribution packages. Existing libvirt domains must be named windows and ubuntu; the existing Reims VM must be named mac. Run `python3 experiments/fusion-picker/picker.py --test` or `--target macos --dry-run` before opening the GUI. Launch with no arguments. On macOS only the Reims target is implemented; Tk may require separate installation. Linux Windows/Ubuntu start requests do not automatically open a console. No bootloader or disk modifications. Six unit tests authored; not executed remotely yet. No hardware compatibility claim.

References: https://reims-vgpu.com/docs/commands/ and https://libvirt.org/manpages/virsh.html . Next: console integration, availability detection and splash screen, then physical-host testing.
