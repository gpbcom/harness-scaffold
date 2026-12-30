"""The 🖥️ Machine section shows the free inodes and space of ``/tmp``, with a warning when few are left (TKT-9, L-205).

On 2026-12-30 ``/tmp``, a tmpfs of 1,048,576 inodes, went from 8,165 free inodes to none in five minutes while its
disk line still showed gigabytes free, and no command of the main session could start.
"""

from __future__ import annotations

# Standard library imports
import re

# First-party imports
from bootstrap_harness.reports.progress.report.sections.machine_section import MachineSection

GIB = 1024**3
TOTAL = 1_048_576


class TestMachineSection:
    def test_the_threshold_is_a_fifth_of_the_volume_s_inodes(self) -> None:
        assert MachineSection.INODES_FREE_MIN_PERCENT == 20

    def test_plenty_of_free_inodes_give_a_plain_line(self) -> None:
        line = MachineSection().inode_line("/tmp", 797_000, TOTAL, 13 * GIB)
        assert line == "🗂️ inodes /tmp: 797,000 free of 1,048,576 (23% used) · 13.0 GiB free"

    def test_few_free_inodes_give_a_warning_on_that_line(self) -> None:
        line = MachineSection().inode_line("/tmp", 8_165, TOTAL, 13 * GIB)
        assert line.startswith("⚠️ inodes /tmp: 8,165 free of 1,048,576 (99% used) · 13.0 GiB free · ")
        assert "below 20% free" in line

    def test_the_warning_starts_just_below_the_threshold(self) -> None:
        section = MachineSection()
        assert section.inode_line("/tmp", 200_000, 1_000_000, GIB).startswith("🗂️")
        assert section.inode_line("/tmp", 199_999, 1_000_000, GIB).startswith("⚠️")

    def test_a_file_system_that_counts_no_inodes_gives_no_warning(self) -> None:
        line = MachineSection().inode_line("/tmp", 0, 0, 2 * GIB)
        assert line == "🗂️ inodes /tmp: not counted by its file system · 2.0 GiB free"

    def test_the_section_shows_the_inode_line_of_tmp_after_its_disks(self) -> None:
        lines = MachineSection().lines()
        found = [index for index, line in enumerate(lines) if re.match(r"^(🗂️|⚠️) inodes /tmp: ", line)]
        assert len(found) == 1
        disks = [index for index, line in enumerate(lines) if line.startswith("💾 disk ")]
        assert disks
        assert found[0] > max(disks)
