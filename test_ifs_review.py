import json
from pathlib import Path
import subprocess
import sys
import unittest

from ifs_review import compare, read_listing


ROOT = Path(__file__).parent
BASELINE = ROOT / "fixtures" / "baseline.txt"
CANDIDATE = ROOT / "fixtures" / "candidate.txt"


class IFSReviewTest(unittest.TestCase):
    def test_compare_sizes_in_bytes_and_preserve_link_target(self):
        report = compare(read_listing(BASELINE), read_listing(CANDIDATE),
                         ["proc/boot/board mode.cfg"])
        self.assertEqual(report["size_changes"], [
            {"path": "proc/boot/telemetry", "before_bytes": 768, "after_bytes": 896}
        ])
        self.assertEqual(report["link_changes"], [
            {"path": "proc/boot/libsensor.so", "before": "libsensor.so.1",
             "after": "libsensor.so.2"}
        ])
        self.assertIn("proc/boot/probe.cfg", report["added"])
        self.assertIn("proc/boot/board mode.cfg", report["removed"])
        self.assertEqual(report["missing_required"], ["proc/boot/board mode.cfg"])

    def test_cli_fails_when_required_path_is_absent(self):
        result = subprocess.run(
            [sys.executable, ROOT / "ifs_review.py", BASELINE, CANDIDATE,
             "--require", "/proc/boot/board mode.cfg"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["missing_required"],
                         ["proc/boot/board mode.cfg"])

    def test_cli_rejects_non_listing(self):
        result = subprocess.run(
            [sys.executable, ROOT / "ifs_review.py", __file__, CANDIDATE],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("expected a dumpifs", result.stderr)
