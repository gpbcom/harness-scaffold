"""A stand-in for the program of a command sink, which records what it is given.

Arguments: the record file, then ``fail`` to exit with an error once recorded, then the notification.
"""

from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    with Path(sys.argv[1]).open("a", encoding="utf-8") as record:
        record.write(sys.argv[-1] + "\n")
    sys.exit(1 if sys.argv[2:-1] == ["fail"] else 0)
