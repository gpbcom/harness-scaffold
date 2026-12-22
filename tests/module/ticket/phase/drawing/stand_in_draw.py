from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    folder = Path(sys.argv[1])
    names = sorted(item.name for item in folder.iterdir() if item.is_file())
    target = folder / ".graphify"
    target.mkdir(exist_ok=True)
    (target / "graph.svg").write_text("<svg>" + ",".join(names) + "</svg>\n", encoding="utf-8")
