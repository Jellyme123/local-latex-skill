"""Per-user runtime, shared by installed copies of the skill."""
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

CACHE = Path(os.getenv("LOCAL_LATEX_HOME", Path.home() / ".cache/local-latex")).resolve()
HASHES = {
    "aarch64-apple-darwin": "a3f1cac7c5678f01661a92212f58480ae3b0634115d880dbc59e2953ded45667",
    "x86_64-apple-darwin": "7c90ef5b6ddb1eb1937e4337add5237b79338e4b9676459fa91187d24d6cdf80",
    "aarch64-unknown-linux-musl": "b10954a95404f3ab2328d2fa59a5ebab8e657f893fab096f98be8db7c0c979b8",
    "x86_64-unknown-linux-musl": "8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7",
    "x86_64-pc-windows-msvc": "f61ce51f0b0ade1015b7de7ef368541c5424e9756ecbd0d7af97d6d48030845f",
}


def compiler(offline=False):
    if os.getenv("TECTONIC_BIN"):
        path = shutil.which(os.environ["TECTONIC_BIN"])
        if not path:
            raise RuntimeError("Invalid TECTONIC_BIN")
        return path
    arch = platform.machine().lower()
    arch = {"arm64": "aarch64", "amd64": "x86_64"}.get(arch, arch)
    system = {"Darwin": "apple-darwin", "Linux": "unknown-linux-musl",
              "Windows": "pc-windows-msvc"}.get(platform.system(), "")
    target = f"{arch}-{system}"
    exe = "tectonic.exe" if os.name == "nt" else "tectonic"
    dest = CACHE / "0.17.0" / target / exe
    bundled = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/bin/override/tectonic"
    path = shutil.which("tectonic") or shutil.which(str(dest)) or shutil.which(str(bundled))
    if path:
        return path
    if offline or target not in HASHES:
        raise RuntimeError("Tectonic unavailable. Run online on a supported platform or set TECTONIC_BIN.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    suffix = "zip" if os.name == "nt" else "tar.gz"
    url = ("https://github.com/tectonic-typesetting/tectonic/releases/download/"
           f"tectonic%400.17.0/tectonic-0.17.0-{target}.{suffix}")
    print("Downloading", url, file=sys.stderr)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        if shutil.which("curl"):
            data = subprocess.check_output(["curl", "-q", "-fsSL", "--max-time", "120",
                                            "--proto", "=https", url])
        else:
            with urllib.request.urlopen(url, timeout=90) as response:
                data = response.read(100_000_000)
        if hashlib.sha256(data).hexdigest() != HASHES[target]:
            raise RuntimeError("Tectonic checksum mismatch")
        archive = Path(tmp) / "archive"
        archive.write_bytes(data)
        binary = Path(tmp) / exe
        if suffix == "zip":
            with zipfile.ZipFile(archive) as z:
                binary.write_bytes(z.read(exe))
        else:
            with tarfile.open(archive) as tar:
                member = next(m for m in tar if m.isfile() and Path(m.name).name == exe)
                binary.write_bytes(tar.extractfile(member).read())
        binary.chmod(0o755)
        binary.replace(dest)
    return str(dest)


def renderer(offline=False):
    dest = CACHE / f"pdf-5.16.0-12.2.0-{sys.implementation.cache_tag}-{platform.machine()}"
    if not dest.exists():
        if offline:
            raise RuntimeError("PDF tools missing. Run install.py online or use --no-review.")
        CACHE.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            staging = Path(tmp) / "packages"
            subprocess.run([sys.executable, "-m", "pip", "--isolated", "install",
                            "--only-binary=:all:", "--target", str(staging),
                            "pypdfium2==5.16.0", "Pillow==12.2.0"],
                           stdout=sys.stderr, check=True, timeout=240)
            staging.rename(dest)
    sys.path.insert(0, str(dest))
