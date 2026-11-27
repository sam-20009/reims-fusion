# SPDX-License-Identifier: GPL-2.0-or-later OR LGPL-3.0-or-later
"""Experimental host-side VM picker; never modifies firmware or disks."""
import argparse
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

def command(target, platform):
    if target == "macos":
        return ["reims-ctl", "start", "mac"]
    if platform.startswith("linux") and target in ("windows", "ubuntu"):
        return ["virsh", "--connect", "qemu:///system", "start", target]
    raise ValueError("Target unsupported on this host")

def launch(target, dry_run=False):
    args = command(target, sys.platform)
    if dry_run:
        return repr(args)
    if not shutil.which(args[0]):
        raise RuntimeError("Missing executable: " + args[0])
    subprocess.run(args, check=True)
    return "Start request accepted"

def gui():
    import tkinter as tk
    from tkinter import messagebox
    import threading
    root = tk.Tk()
    root.title("Reims Fusion — OS Picker")
    root.geometry("680x320")
    root.configure(bg="#17191e")
    tk.Label(root, text="Choose your operating system", bg="#17191e",
             fg="white", font=("Helvetica", 21)).pack(pady=40)
    status = tk.StringVar(value="Existing virtual machines only")
    bar = tk.Frame(root, bg="#17191e")
    bar.pack()
    buttons = []
    def start(target):
        for b in buttons:
            b.configure(state="disabled")
        status.set("Starting " + target + "…")
        def worker():
            try:
                result = launch(target)
            except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
                result = str(exc)
            root.after(0, lambda: finish(result))
        threading.Thread(target=worker, daemon=True).start()
    def finish(result):
        status.set(result)
        for b in buttons:
            b.configure(state="normal")
    for target in ("windows", "ubuntu", "macos"):
        b = tk.Button(bar, text=target if target == "macos" else target.title(),
                      width=14, height=4, command=lambda t=target: start(t))
        b.pack(side="left", padx=8)
        buttons.append(b)
    tk.Label(root, textvariable=status, bg="#17191e", fg="white",
             wraplength=620).pack(pady=28)
    root.mainloop()

class Tests(unittest.TestCase):
    def test_mac(self):
        self.assertEqual(command("macos", "linux"), ["reims-ctl", "start", "mac"])
        self.assertEqual(command("macos", "darwin"), ["reims-ctl", "start", "mac"])
    def test_linux(self):
        for target in ("windows", "ubuntu"):
            self.assertEqual(command(target, "linux")[-2:], ["start", target])
    def test_other_host(self):
        with self.assertRaises(ValueError):
            command("windows", "darwin")
    def test_unknown(self):
        with self.assertRaises(ValueError):
            command("unknown", "linux")
    @patch("subprocess.run")
    def test_dry_run(self, run):
        launch("macos", True)
        run.assert_not_called()
    @patch("shutil.which", return_value=None)
    def test_missing(self, which):
        with self.assertRaises(RuntimeError):
            launch("macos")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["windows", "ubuntu", "macos"])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=[sys.argv[0]])
    elif args.target:
        try:
            print(launch(args.target, args.dry_run))
        except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as exc:
            parser.exit(1, str(exc) + "\n")
    elif args.dry_run:
        parser.error("--dry-run requires --target")
    else:
        gui()
