"""Make `python3 play.py` use the project's own environment automatically.

Chapters 8 to 14 need libraries (numpy, pandas, matplotlib, scipy, scikit-learn).
They live in a private virtual environment in `.venv/`, so nothing else on the
computer is affected. If that folder exists and we are not already running
inside it, restart the same command with the environment's Python.

Standard library only, so it works before any libraries are installed.
Set VIDYA_NO_VENV=1 to switch this off.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


def venv_python(root: Path) -> Path | None:
    for candidate in (root / ".venv" / "bin" / "python",
                      root / ".venv" / "Scripts" / "python.exe"):
        if candidate.exists():
            return candidate
    return None


def use_project_venv(script: str) -> None:
    root = Path(script).resolve().parent
    if os.environ.get("VIDYA_NO_VENV") == "1":
        return
    py = venv_python(root)
    if py is None:
        return
    try:
        inside = Path(sys.prefix).resolve() == (root / ".venv").resolve()
    except OSError:
        inside = False
    if inside:
        return
    os.environ["VIDYA_NO_VENV"] = "1"          # never loop, even if something is odd
    os.execv(str(py), [str(py), str(Path(script).resolve()), *sys.argv[1:]])
