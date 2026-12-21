import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LocalBuild(unittest.TestCase):
    def test_build_and_failed_rebuild(self):
        with tempfile.TemporaryDirectory(prefix="本地 latex ") as tmp:
            src = Path(tmp) / "main file.tex"
            src.write_bytes((ROOT / "examples/hello.tex").read_bytes())
            cmd = [sys.executable, str(ROOT / "local-latex/scripts/compile.py"),
                   "--offline", str(src)]
            pdf = src.parent / "build/main file.pdf"
            self.assertEqual(subprocess.check_output(cmd, text=True).strip(), str(pdf.resolve()))
            original = pdf.read_bytes()
            self.assertTrue(original.startswith(b"%PDF-"))
            src.write_text(r"\undefinedCommandHere", encoding="utf-8")
            self.assertNotEqual(subprocess.run(cmd).returncode, 0)
            self.assertEqual(pdf.read_bytes(), original)
            self.assertIn(b"Undefined control sequence", pdf.with_suffix(".build.log").read_bytes())
