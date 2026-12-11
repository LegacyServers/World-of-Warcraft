#!/usr/bin/env python3
"""Windows doctor and host. Hermetic: no Docker daemon and no package install."""

from __future__ import annotations

import importlib.util
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
OPS = ROOT / "scripts" / "setup_ops.py"
ALPHA_BUILD = "docker build -f docker/alpha-core/Dockerfile -t wow-alpha-core ."


def load_ops():
    spec = importlib.util.spec_from_file_location("windows_host_setup_ops", OPS)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def command_of(args, kwargs) -> list[str]:
    if args:
        raw = args[0]
    else:
        raw = kwargs.get("args", [])
    return [str(part) for part in raw]


def windows_os(module):
    """Fake os.name for setup_ops without switching pathlib to WindowsPath."""
    real = module.os

    class _OS:
        name = "nt"

        def __getattr__(self, item):
            return getattr(real, item)

    return mock.patch.object(module, "os", _OS())


class WindowsHostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ops = load_ops()

    def test_windows_doctor_skips_linux_uname(self):
        calls: list[list[str]] = []

        def run(*args, **kwargs):
            argv = command_of(args, kwargs)
            calls.append(argv)
            if any(part == "uname" or part.startswith("uname ") for part in argv):
                raise AssertionError("uname was called")
            stdout = ""
            if argv[:2] == ["bash", str(ROOT / "docker" / "runtime" / "mariadb_tune.sh")]:
                stdout = "pool=512M\nflush=O_DIRECT\nmemtotal_kb=8388608\n"
            return subprocess.CompletedProcess(argv, 0, stdout=stdout, stderr="")

        def which(name: str):
            if name == "sudo":
                return None
            return "C:\\bin\\" + name

        stdout = io.StringIO()
        with (
            windows_os(self.ops),
            mock.patch.object(self.ops.platform, "machine", return_value="AMD64"),
            mock.patch.object(self.ops.subprocess, "run", side_effect=run),
            mock.patch.object(self.ops.shutil, "which", side_effect=which),
            redirect_stdout(stdout),
        ):
            self.ops.cmd_doctor()
        self.assertFalse(any("uname" in part for cmd in calls for part in cmd))
        cpu = [line for line in stdout.getvalue().splitlines() if "cpu" in line]
        self.assertEqual(len(cpu), 1)
        self.assertIn("ok", cpu[0])
        self.assertNotIn("missing", cpu[0])
        self.assertIn("AMD64", cpu[0])
        self.assertNotIn("sudo", stdout.getvalue())

    def test_windows_host_prints_alpha_build(self):
        calls: list[list[str]] = []

        def run(*args, **kwargs):
            argv = command_of(args, kwargs)
            calls.append(argv)
            blob = " ".join(argv)
            if "install-packages.sh" in blob or "host-setup.sh" in blob:
                raise AssertionError(blob)
            return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")

        stdout = io.StringIO()
        with (
            windows_os(self.ops),
            mock.patch.object(self.ops.shutil, "which", return_value=r"C:\Program Files\Docker\docker.exe"),
            mock.patch.object(self.ops.subprocess, "run", side_effect=run),
            redirect_stdout(stdout),
        ):
            code = self.ops.main(["host"])
        self.assertEqual(code, 0)
        self.assertEqual(stdout.getvalue().splitlines(), [ALPHA_BUILD])
        self.assertEqual(calls, [])
        joined = " ".join(" ".join(cmd) for cmd in calls)
        self.assertNotIn("install-packages.sh", joined)
        self.assertNotIn("host-setup.sh", joined)


if __name__ == "__main__":
    unittest.main()
