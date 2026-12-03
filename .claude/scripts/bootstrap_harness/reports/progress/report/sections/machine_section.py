from __future__ import annotations

# Standard library imports
import os
import shutil
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.reports.progress.models.exceptions import SEReportSourceFailed
from bootstrap_harness.reports.progress.report.report_commands import ReportCommands


class MachineSection:
    """The 🖥️ Machine section of the progress report: CPU, load, memory, swap, processes, containers, disks (TKT-9).

    Attributes:
        CPU_SAMPLE_S (float): The seconds between the two readings of ``/proc/stat``.
        DISKS (Tuple[str, ...]): The file systems whose free space is shown: ``/tmp`` because its quota filling up
            has broken ticket checks before.
        GIB (int): The bytes of a gibibyte.
        CLAUDE (str): The name of a Claude Code process.
        commands (ReportCommands): Runs ``docker``.
        logger (Logger): Logger instance.

    Notes:
        Every figure is read from ``/proc`` and the file systems, without ``top`` or ``free``, and each one that
        cannot be read gives its own ⚠️ line: on a machine without ``/proc`` the disks still show.
    """

    CPU_SAMPLE_S: ClassVar[float] = 0.5
    DISKS: ClassVar[Tuple[str, ...]] = ("/", "/tmp")
    GIB: ClassVar[int] = 1024**3
    CLAUDE: ClassVar[str] = "claude"

    def __init__(self, commands: Optional[ReportCommands] = None, logger: Optional[Logger] = None) -> None:
        """Create the section.

        Args:
            commands (Optional[ReportCommands]): Runs ``docker``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.commands = commands if commands else ReportCommands(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _cpu_times(self) -> Tuple[int, int]:
        """Return the total and idle CPU time since boot, from ``/proc/stat``.

        Returns:
            Tuple[int, int]: The total and idle CPU time since boot.
        """
        self.logger.debug("Returning the total and idle CPU time since boot, from ``/proc/stat``.")
        fields = [int(value) for value in Path("/proc/stat").read_text(encoding="utf-8").split("\n", 1)[0].split()[1:]]
        return sum(fields), fields[3] + (fields[4] if len(fields) > 4 else 0)

    def _cpu_line(self) -> str:
        """Return the CPU used over a short sample, the cores and the load.

        Returns:
            str: The line of the CPU used, the cores and the load.
        """
        self.logger.debug("Returning the CPU used over a short sample, the cores and the load.")
        total, idle = self._cpu_times()
        time.sleep(self.CPU_SAMPLE_S)
        total_2, idle_2 = self._cpu_times()
        used = 100 * (1 - (idle_2 - idle) / max(1, total_2 - total))
        load = " / ".join(f"{value:.2f}" for value in os.getloadavg())
        return f"🧮 CPU {used:.1f}% used of {os.cpu_count()} cores · 📈 load {load}"

    def _memory_lines(self) -> List[str]:
        """Return the memory used and available, and the swap, from ``/proc/meminfo``.

        Returns:
            List[str]: The lines of the memory and the swap.
        """
        self.logger.debug("Returning the memory used and available, and the swap, from ``/proc/meminfo``.")
        info: Dict[str, int] = {}
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            name, _, value = line.partition(":")
            info[name] = int(value.split()[0]) * 1024 if value.split() else 0
        total, available = info["MemTotal"], info["MemAvailable"]
        swap_total, swap_free = info.get("SwapTotal", 0), info.get("SwapFree", 0)
        return [
            f"🧠 RAM {self._gib(total - available)} used of {self._gib(total)} · {self._gib(available)} available",
            f"💾 swap {self._gib(swap_total - swap_free)} used of {self._gib(swap_total)}",
        ]

    def _claude_processes(self) -> int:
        """Return how many Claude Code processes run, read from each process's command line.

        Returns:
            int: The number of Claude Code processes.
        """
        self.logger.debug("Returning how many Claude Code processes run, read from each process's command line.")
        count = 0
        for folder in Path("/proc").iterdir():
            if not folder.name.isdigit():
                continue
            try:
                words = (folder / "cmdline").read_bytes().split(b"\0")
            except OSError:
                continue
            count += any(Path(word.decode("utf-8", "replace")).name == self.CLAUDE for word in words[:2] if word)
        return count

    def _gib(self, size: int) -> str:
        """Return a size in gibibytes with one decimal.

        Args:
            size (int): The size in bytes.

        Returns:
            str: The size in gibibytes, with one decimal.
        """
        return f"{size / self.GIB:.1f} GiB"

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self) -> List[str]:
        """Return the 🖥️ Machine section.

        Returns:
            List[str]: The CPU and load, the memory, the swap, the processes and containers, and each disk.
        """
        lines: List[str] = []
        try:
            lines.append(self._cpu_line())
        except (OSError, ValueError, IndexError):
            self.logger.warning("The CPU cannot be read.")
            lines.append("⚠️ CPU: /proc/stat cannot be read.")
        try:
            lines += self._memory_lines()
        except (OSError, ValueError, KeyError):
            self.logger.warning("The memory cannot be read.")
            lines.append("⚠️ RAM: /proc/meminfo cannot be read.")
        try:
            claude = str(self._claude_processes())
        except OSError:
            claude = "?"
        try:
            containers = str(len(self.commands.output(["docker", "ps", "-q"]).split()))
        except SEReportSourceFailed:
            containers = "docker not available"
        lines.append(f"🤖 claude processes: {claude} · 🐳 containers: {containers}")
        for disk in self.DISKS:
            try:
                usage = shutil.disk_usage(disk)
            except OSError:
                lines.append(f"⚠️ disk {disk}: cannot be read.")
                continue
            used = 100 * usage.used // max(1, usage.total)
            lines.append(f"💾 disk {disk}: {self._gib(usage.free)} free of {self._gib(usage.total)} ({used}% used)")
        return lines
