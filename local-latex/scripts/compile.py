"""Compile a trusted LaTeX project locally, retry common errors and review the PDF."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from repair import repair
from review import review
from runtime import compiler, CACHE


def tex_environment(work):
    env = os.environ.copy()
    if os.name == "nt" and not (env.get("FONTCONFIG_FILE") or env.get("FONTCONFIG_PATH")):
        from xml.sax.saxutils import escape
        # Standalone Windows Tectonic has no bundled fonts.conf.
        fonts = [Path(env["WINDIR"]) / "Fonts"]
        if env.get("LOCALAPPDATA"):
            fonts.append(Path(env["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts")
        config = work / "fonts.conf"
        dirs = "".join(f"<dir>{escape(path.as_posix())}</dir>" for path in fonts)
        cache = escape((CACHE / "fontconfig").as_posix())
        config.write_text(f"<fontconfig>{dirs}<cachedir>{cache}</cachedir></fontconfig>",
                          encoding="utf-8")
        env["FONTCONFIG_FILE"] = str(config)
    return env


def attempt(engine, src, work, args):
    cmd = [engine, "--untrusted", "--keep-logs", "--outdir", str(work)]
    if args.offline:
        cmd.append("--only-cached")
    cmd.extend(["--", str(src)])
    try:
        # Windows Fontconfig can fail to open a config under a Unicode project path.
        with tempfile.TemporaryDirectory() as cfg:
            result = subprocess.run(cmd, cwd=src.parent, env=tex_environment(Path(cfg)),
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    timeout=args.timeout)
        console = result.stdout.decode(errors="replace")
        status = result.returncode
    except subprocess.TimeoutExpired:
        return 124, "Compilation timed out.\n", None
    print(console.rstrip(), file=sys.stderr)
    details = work / src.with_suffix(".log").name
    if details.is_file():
        console += "\n" + details.read_text(errors="replace")
    return status, console, work / src.with_suffix(".pdf").name


def build(src, out, args):
    engine = compiler(args.offline)
    log = out / (src.stem + ".build.log")
    pdf = out / src.with_suffix(".pdf").name
    print("Log:", log, file=sys.stderr)
    edits = []
    text = None
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        root = Path(tmp)
        history = root / "history"
        for index in range(args.retries + 1):
            work = root / str(index)
            work.mkdir()
            current = src
            if edits:
                with tempfile.NamedTemporaryFile(dir=src.parent, suffix=".tex",
                                                 mode="wb", delete=False) as f:
                    current = Path(f.name)
                    f.write(text.encode("utf-8"))
            try:
                status, transcript, candidate = attempt(engine, current, work, args)
            finally:
                if edits:
                    current.unlink(missing_ok=True)
            with history.open("a", encoding="utf-8") as stream:
                stream.write(f"\nAttempt {index + 1}: {edits[-1] if edits else 'original'}\n{transcript}")
            if status == 0 and candidate and candidate.is_file():
                with candidate.open("rb") as stream:
                    if stream.read(5) == b"%PDF-":
                        break
            if index < args.retries and status and status != 124:
                if text is None:
                    try:
                        text = src.read_bytes().decode("utf-8")
                    except UnicodeDecodeError:
                        text = ""
                change = repair(text, current.name, transcript)
                if change:
                    text, message = change
                    edits.append(message)
                    print("Retry:", message, file=sys.stderr)
                    continue
            history.replace(log)
            print("Build failed. No new PDF published.", file=sys.stderr)
            return status or 1
        history.replace(log)
        if edits:
            with tempfile.NamedTemporaryFile(dir=out, prefix=src.stem + ".fixed-",
                                             suffix=".tex", delete=False) as fixed:
                fixed.write(text.encode("utf-8"))
            print("Corrected copy:", fixed.name, file=sys.stderr)
        candidate.replace(pdf)
    print(pdf, flush=True)
    if not args.no_review:
        try:
            path, issues = review(pdf, transcript, args.offline)
        except Exception as exc:
            print("PDF saved, review failed:", exc, file=sys.stderr)
            return 3
        print("Review:", path, *issues, sep="\n", file=sys.stderr)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--outdir", type=Path, help="default: build beside the source")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--timeout", type=int, default=300, help="seconds per attempt")
    parser.add_argument("--retries", type=int, choices=range(4), default=3)
    parser.add_argument("--no-review", action="store_true")
    args = parser.parse_args()
    src = args.source.resolve()
    if not src.is_file() or src.suffix.lower() != ".tex":
        parser.error("expected an existing .tex file")
    if args.timeout <= 0:
        parser.error("timeout must be positive")
    out = (args.outdir or src.parent / "build").resolve()
    out.mkdir(parents=True, exist_ok=True)
    return build(src, out, args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
