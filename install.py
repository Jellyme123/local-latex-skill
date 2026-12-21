"""Install local-latex into one or both local agent directories."""
import argparse
from pathlib import Path
import shutil
import sys
import time

source = Path(__file__).resolve().parent / "local-latex"
sys.path.insert(0, str(source / "scripts"))
from runtime import compiler, renderer

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--agent", choices=["claude", "codex", "both"], default="both")
args = parser.parse_args()
targets = ["claude", "codex"] if args.agent == "both" else [args.agent]
if sys.version_info < (3, 10):
    parser.error("Python 3.10+ with pip is required")
engine = compiler()
print("Engine:", engine)
renderer()
import subprocess
subprocess.run([sys.executable, str(source / "scripts/compile.py"),
                str(source.parent / "examples/hello.tex"), "-o", str(source.parent / "build")],
               check=True)
for agent in targets:
    dest = Path.home() / f".{agent}/skills/local-latex"
    if dest.exists():
        # Keep backups outside the agent's skill discovery directory.
        backup = dest.parent.parent / "local-latex-backups" / str(time.time_ns())
        backup.parent.mkdir(parents=True, exist_ok=True)
        dest.rename(backup)
        print("Backup:", backup)
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__"))
    print("Installed:", dest)
