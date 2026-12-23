"""CLI entrypoint for the Bank Campaign Analysis suite.

Usage:
    python analyze.py
    python analyze.py --cost-per-call 3.0 --revenue-per-sub 150
"""
from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bank_campaign.cli import main

if __name__ == "__main__":
    main()
