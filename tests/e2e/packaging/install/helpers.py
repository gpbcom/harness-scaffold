from __future__ import annotations

import gzip
import hashlib
import io
import os
import platform
import shutil
import subprocess
import tarfile
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT: Path = Path(__file__).resolve().parents[4]
SHELL_SCRIPT: Path = ROOT / "packaging" / "install" / "install.sh"
POWERSHELL_SCRIPT: Path = ROOT / "packaging" / "install" / "install.ps1"
STUB_VERSION: str = "1.2.3"
SHELL_PLATFORMS: List[str] = ["linux-x86_64", "linux-arm64", "macos-x86_64", "macos-arm64"]
POWERSHELL_PLATFORMS: List[str] = ["windows-x86_64"]
SENTINEL: str = "ghp_e2eSentinelNotARealToken000000000000"
RUN_TIMEOUT_S: int = 300


def running_platform() -> Optional[str]:
    """Return ``<os>-<arch>`` of this machine as the scripts name it, or None when unsupported."""
    systems = {"Linux": "linux", "Darwin": "macos", "Windows": "windows"}
    machines = {"x86_64": "x86_64", "amd64": "x86_64", "arm64": "arm64", "aarch64": "arm64"}
    system = systems.get(platform.system())
    machine = machines.get(platform.machine().lower())
    if system is None or machine is None:
        return None
    found = f"{system}-{machine}"
    if found in SHELL_PLATFORMS or found in POWERSHELL_PLATFORMS:
        return found
    return None


def _suffix(target: str) -> str:
    """Return the archive suffix of a platform."""
    return "zip" if target.startswith("windows-") else "tar.gz"


def frozen_archive() -> Optional[Path]:
    """Return the frozen archive of the running platform found in ``HSCAFFOLD_FROZEN_ARCHIVE``, or None."""
    folder = os.environ.get("HSCAFFOLD_FROZEN_ARCHIVE")
    target = running_platform()
    if not folder or target is None:
        return None
    ending = f"-{target}.{_suffix(target)}"
    for candidate in sorted(Path(folder).glob("hscaffold-*")):
        if candidate.is_file() and candidate.name.endswith(ending):
            return candidate.resolve()
    return None


def archive_version(archive: Path) -> str:
    """Return the ``<version>`` of ``hscaffold-<version>-<os>-<arch>.<suffix>``."""
    name = archive.name
    for suffix in (".tar.gz", ".zip"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    parts = name.split("-")
    return "-".join(parts[1:-2])


def stub_archive(folder: Path, version: str, platform: str) -> Path:
    """Write a stub archive of one platform under its top folder and return its path."""
    top = f"hscaffold-{version}-{platform}"
    windows = platform.startswith("windows-")
    folder.mkdir(parents=True, exist_ok=True)
    program = "hscaffold.exe" if windows else "hscaffold"
    body = b"MZ not runnable\n" if windows else f"#!/bin/sh\necho 'hscaffold {version}'\n".encode()
    members = [
        (f"{top}/{program}", body, 0o644 if windows else 0o755),
        (f"{top}/LICENSE", b"Stub licence.\n", 0o644),
        (f"{top}/lib/stub.txt", b"stub library\n", 0o644),
    ]
    target = folder / f"{top}.{_suffix(platform)}"
    if windows:
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zipped:
            for name, content, mode in members:
                entry = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                entry.external_attr = (0o100000 | mode) << 16
                entry.compress_type = zipfile.ZIP_DEFLATED
                zipped.writestr(entry, content)
    else:
        with (
            target.open(mode="wb") as handle,
            gzip.GzipFile(fileobj=handle, mode="wb", mtime=0) as compressed,
            tarfile.TarFile(fileobj=compressed, mode="w") as archive,
        ):
            for name, content, mode in members:
                header = tarfile.TarInfo(name)
                header.size = len(content)
                header.mode = mode
                header.mtime = 1767225600
                archive.addfile(header, io.BytesIO(content))
    return target


def write_sums(folder: Path) -> Path:
    """Write ``SHA256SUMS`` for every archive of the folder, sorted by name."""
    archives = sorted(
        (path for path in folder.iterdir() if path.name.endswith((".tar.gz", ".zip"))),
        key=lambda path: path.name,
    )
    lines = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in archives]
    target = folder / "SHA256SUMS"
    target.write_text("".join(lines), encoding="utf-8", newline="\n")
    return target


def tamper(archive: Path) -> None:
    """Append one byte to the archive."""
    archive.write_bytes(archive.read_bytes() + b"\x00")


def snapshot(*folders: Path) -> Dict[str, Tuple[bytes, int]]:
    """Map the posix path of every file below the folders to its bytes and modification time.

    PowerShell writes its own startup cache below ``AppData/Local/Microsoft/PowerShell`` of the home it runs
    with, whatever the script does, so that folder is left out.
    """
    found: Dict[str, Tuple[bytes, int]] = {}
    for folder in folders:
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if path.is_file() and "AppData/Local/Microsoft/PowerShell/" not in path.as_posix():
                found[path.absolute().as_posix()] = (path.read_bytes(), path.stat().st_mtime_ns)
    return found


def run_shell(env: Dict[str, str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run ``install.sh`` with ``sh``, stdin closed."""
    return subprocess.run(
        ["sh", str(SHELL_SCRIPT)],
        env=env,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=RUN_TIMEOUT_S,
    )


def powershell() -> Optional[str]:
    """Return the PowerShell found on the machine, ``pwsh`` first."""
    return shutil.which("pwsh") or shutil.which("powershell")


def run_powershell(env: Dict[str, str], cwd: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    """Run ``install.ps1`` with the PowerShell found on the machine, stdin closed."""
    program = powershell()
    assert program is not None, "no PowerShell is installed"
    command = [
        program,
        "-NoProfile",
        "-NonInteractive",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(POWERSHELL_SCRIPT),
        *arguments,
    ]
    return subprocess.run(
        command,
        env=env,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=False,
        timeout=RUN_TIMEOUT_S,
    )
