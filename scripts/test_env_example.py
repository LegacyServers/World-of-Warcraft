#!/usr/bin/env python3
"""Copied .env examples must not assign WOW_VOLUME_MOUNT before host classifies the disk."""

from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / ".env.example"


class EnvExampleTests(unittest.TestCase):
    def test_example_leaves_volume_mount_commented(self):
        text = EXAMPLE.read_text(encoding="utf-8")
        offenders = []
        for number, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("WOW_VOLUME_MOUNT="):
                offenders.append(f"{number}: {line}")
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
