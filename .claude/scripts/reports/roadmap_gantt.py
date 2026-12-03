#!/usr/bin/env python3
from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bootstrap_harness.reports.gantt.commands.roadmap_gantt_command import RoadmapGanttCommand

    sys.exit(RoadmapGanttCommand().main(sys.argv[1:]))
