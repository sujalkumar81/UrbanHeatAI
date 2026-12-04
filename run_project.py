"""Run the local submission, setting up its Python environment on first use."""
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIREMENTS = ROOT / "requirements.txt"


def dependencies_ready():
    for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines():
        name, version = line.split("==")
        try:
            if metadata.version(name) != version:
                return False
        except metadata.PackageNotFoundError:
            return False
    return True


def main():
    if sys.version_info[:2] not in {(3, 11), (3, 12), (3, 13), (3, 14)}:
        sys.exit("Use Python 3.11–3.14 (64-bit) for these pinned research packages.")
    if not __debug__:
        sys.exit("Remove -O or PYTHONOPTIMIZE to enable all integrity checks.")
    if dependencies_ready():
        from urbanheat.pipeline import run
        run()
        return 0
    env = ROOT / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if Path(sys.prefix).resolve() != env.resolve():
        if not python.exists():
            print("Creating a Python environment in the project folder.", flush=True)
            subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
        return subprocess.run([str(python), str(Path(__file__).resolve())]).returncode
    print("Installing the research packages in .venv (internet needed for first setup).", flush=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(REQUIREMENTS)], check=True)
    if not dependencies_ready():
        sys.exit("Package setup is incomplete. Check the pip output and available Python version.")
    return subprocess.run([sys.executable, str(Path(__file__).resolve())]).returncode


if __name__ == "__main__":
    sys.exit(main())
