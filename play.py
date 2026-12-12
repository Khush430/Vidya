#!/usr/bin/env python3
"""Vidya: The Data Detective Agency.

    python3 play.py            start playing
    python3 play.py help       all commands
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine.bootstrap import use_project_venv  # noqa: E402

use_project_venv(__file__)   # switch to .venv/ if it exists (for chapters 8-14)

if sys.version_info < (3, 10):
    sys.exit(f"Vidya needs Python 3.10 or newer. You have {sys.version.split()[0]}.\n"
             "Install a newer Python from python.org (it is free), then run: python3 play.py")

from engine.cli import main  # noqa: E402

if __name__ == "__main__":
    main(sys.argv)
