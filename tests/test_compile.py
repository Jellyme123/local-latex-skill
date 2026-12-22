import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LocalBuild(unittest.TestCase):
    def test_build_and_failed_rebuild(self):
        with tempfile.TemporaryDirectory(prefix="\u672c\u5730 latex ") as tmp:
            src = Path(tmp) / "main file.tex"
            src.write_bytes((ROOT / "examples/hello.tex").read_bytes())
            cmd = [sys.executable, str(ROOT / "local-latex/scripts/compile.py"),
                   "--offline", str(src)]
            pdf = src.parent / "build/main file.pdf"
            self.assertEqual(subprocess.check_output(cmd, text=True).strip(), str(pdf.resolve()))
            log = pdf.with_suffix(".build.log").read_bytes()
            self.assertNotIn(b"Fontconfig error: Cannot load default config file", log)
            original = pdf.read_bytes()
            self.assertTrue(original.startswith(b"%PDF-"))
            src.write_text(r"\undefinedCommandHere", encoding="utf-8")
            self.assertNotEqual(subprocess.run(cmd).returncode, 0)
            self.assertEqual(pdf.read_bytes(), original)
            self.assertIn(b"Undefined control sequence", pdf.with_suffix(".build.log").read_bytes())

    def run_example(self, name, *options, crlf=False):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        src = folder / name
        original = (ROOT / "examples" / name).read_bytes()
        if crlf:
            original = original.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        src.write_bytes(original)
        result = subprocess.run([sys.executable, str(ROOT / "local-latex/scripts/compile.py"),
                                 "--offline", str(src), *options], capture_output=True, text=True)
        self.assertEqual(src.read_bytes(), original)
        return folder / "build", result

    def test_retry_limit(self):
        out, result = self.run_example("repair.tex", "--retries", "1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((out / "repair.pdf").exists())
        self.assertEqual(result.stderr.count("Retry:"), 1)

    def test_corrected_copy(self):
        out, result = self.run_example("repair.tex")
        self.assertEqual(result.returncode, 0, result.stderr)
        fixed, = out.glob("repair.fixed-*.tex")
        self.assertIn(r"\section{Results}", fixed.read_text())
        self.assertIn(r"Research \& development", fixed.read_text())
        self.assertTrue((out / "repair.pdf").is_file())

    def test_windows_line_endings(self):
        out, result = self.run_example("repair.tex", crlf=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Retry: line 4:", result.stderr)
        fixed, = out.glob("repair.fixed-*.tex")
        data = fixed.read_bytes()
        self.assertEqual(data.count(b"\r\n"), 5)
        self.assertNotIn(b"\r\r", data)

    def test_visual_feedback(self):
        import json
        out, result = self.run_example("layout.tex")
        self.assertEqual(result.returncode, 0, result.stderr)
        review, = out.glob("layout.review-*")
        report = json.loads((review / "report.json").read_text())
        self.assertIn("Overfull", str(report["warnings"]))
        first, second = report["pages"]
        self.assertIn("right edge", str(first["issues"]))
        self.assertIn("Blank page", str(second["issues"]))
        for page in report["pages"]:
            self.assertIn(page["image"], (review / "index.html").read_text(encoding="utf-8"))
            self.assertTrue((review / page["image"]).read_bytes().startswith(b"\x89PNG"))

    def test_no_review(self):
        out, result = self.run_example("hello.tex", "--no-review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(list(out.glob("*.review-*")))
