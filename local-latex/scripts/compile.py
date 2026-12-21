"""Compile one LaTeX project locally with Tectonic."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def compiler():
    if os.environ.get("TECTONIC_BIN"):
        return shutil.which(os.environ["TECTONIC_BIN"])
    bundled = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/tectonic"
    return shutil.which("tectonic") or shutil.which(str(bundled))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--outdir", type=Path, help="default: build beside the source")
    parser.add_argument("--offline", action="store_true", help="only use cached TeX resources")
    parser.add_argument("--timeout", type=int, default=300, help="seconds (default 300)")
    args = parser.parse_args()
    src = args.source.resolve()
    if not src.is_file() or src.suffix.lower() != ".tex":
        parser.error("expected an existing .tex file")
    if args.timeout <= 0:
        parser.error("timeout must be positive")
    engine = compiler()
    if not engine:
        parser.error("Install Tectonic (macOS: brew install tectonic) or set TECTONIC_BIN")
    out = (args.outdir or src.parent / "build").resolve()
    out.mkdir(parents=True, exist_ok=True)
    pdf = src.with_suffix(".pdf").name
    log = out / (src.stem + ".build.log")
    # Stage each run separately so an old PDF cannot pass as a new result.
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        cmd = [engine, "--untrusted", "--keep-logs", "--outdir", tmp]
        if args.offline:
            cmd.append("--only-cached")
        cmd.extend(["--", str(src)])
        with open(Path(tmp) / "console.txt", "wb") as stream:
            try:
                result = subprocess.run(cmd, cwd=src.parent, stdout=stream,
                                        stderr=subprocess.STDOUT, timeout=args.timeout)
                status = result.returncode
            except subprocess.TimeoutExpired:
                stream.write(b"\nCompilation timed out.\n")
                status = 124
        console = (Path(tmp) / "console.txt").read_bytes()
        details = (Path(tmp) / pdf).with_suffix(".log")
        report = Path(tmp) / "report.txt"
        report.write_bytes(console + (b"\n" + details.read_bytes() if details.exists() else b""))
        report.replace(log)
        print(console.decode(errors="replace").rstrip(), file=sys.stderr)
        print("Log:", log, file=sys.stderr)
        candidate = Path(tmp) / pdf
        if status or not candidate.is_file():
            print("Build failed. No new PDF published.", file=sys.stderr)
            return status or 1
        with candidate.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                print("Invalid PDF header", file=sys.stderr)
                return 1
        candidate.replace(out / pdf)
        print(out / pdf)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except OSError as error:
        sys.exit(str(error))
