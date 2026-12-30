from __future__ import annotations

# Standard library imports
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional, Tuple

# Third-party imports
import psutil

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading


class MachineMeter:
    """Reads the CPU, the memory and the temporary folder's volume of the machine.

    Attributes:
        CPU_SAMPLE_INTERVAL_S (ClassVar[float]): How long the default CPU reader samples, in seconds.
        cpu_reader (Callable[[], float]): Gives the CPU in use, in percent.
        memory_reader (Callable[[], Tuple[int, int]]): Gives the memory in use and the total, in bytes.
        volume_reader (Callable[[Path], Tuple[int, int, int, int]]): Given a folder that exists, gives the free
            inodes, total inodes, free bytes and total bytes of its volume.
        temp_folder (Path): The run's temporary folder.
        logger (Logger): The logger of the meter.

    Notes:
        - Reading the machine costs no model call (UC-F5-10).
        - The CPU and the memory are read through psutil on Windows, macOS and Linux. The volume is read through
          ``os.statvfs``, which Windows does not have.
        - A figure that cannot be read is ``None``, which the report prints as ``not known``.
    """

    CPU_SAMPLE_INTERVAL_S: ClassVar[float] = 0.1

    def __init__(
        self,
        cpu_reader: Optional[Callable[[], float]] = None,
        memory_reader: Optional[Callable[[], Tuple[int, int]]] = None,
        volume_reader: Optional[Callable[[Path], Tuple[int, int, int, int]]] = None,
        temp_folder: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the meter.

        Args:
            cpu_reader (Optional[Callable[[], float]]): Gives the CPU in use, in percent; psutil's when ``None``.
            memory_reader (Optional[Callable[[], Tuple[int, int]]]): Gives the memory in use and the total, in bytes;
                psutil's when ``None``.
            volume_reader (Optional[Callable[[Path], Tuple[int, int, int, int]]]): Gives the free inodes, total inodes,
                free bytes and total bytes of a folder's volume; ``os.statvfs``'s when ``None``.
            temp_folder (Optional[Path]): The run's temporary folder; the system's when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.cpu_reader = cpu_reader if cpu_reader else self._default_cpu
        self.memory_reader = memory_reader if memory_reader else self._default_memory
        self.volume_reader = volume_reader if volume_reader else self._default_volume
        self.temp_folder = temp_folder if temp_folder else Path(tempfile.gettempdir())
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _default_cpu(self) -> float:
        """Read the CPU in use through psutil.

        Returns:
            float: The CPU in use, in percent.
        """
        return float(psutil.cpu_percent(interval=self.CPU_SAMPLE_INTERVAL_S))

    def _default_memory(self) -> Tuple[int, int]:
        """Read the memory in use and the total through psutil.

        Returns:
            Tuple[int, int]: The memory in use and the total, in bytes.
        """
        memory = psutil.virtual_memory()
        self.logger.debug("Asked psutil for the memory of the machine.")
        return (int(memory.total - memory.available), int(memory.total))

    def _default_volume(self, folder: Path) -> Tuple[int, int, int, int]:
        """Read the inodes and bytes of a folder's volume through ``os.statvfs``.

        Args:
            folder (Path): A folder that exists.

        Returns:
            Tuple[int, int, int, int]: The free inodes, total inodes, free bytes and total bytes.

        Raises:
            NotImplementedError: If the system has no ``statvfs``.
        """
        if not hasattr(os, "statvfs"):
            self.logger.error("This system has no statvfs.")
            raise NotImplementedError("This system has no statvfs.")
        stats = os.statvfs(folder)
        self.logger.debug("Asked statvfs for the temporary volume.")
        return (stats.f_favail, stats.f_files, stats.f_bavail * stats.f_frsize, stats.f_blocks * stats.f_frsize)

    def _existing_folder(self) -> Path:
        """Find the temporary folder, or its closest parent that exists.

        Returns:
            Path: The folder to read the volume of.
        """
        for folder in (self.temp_folder, *self.temp_folder.parents):
            if folder.is_dir():
                self.logger.debug("Chose the folder whose volume is read.")
                return folder
        self.logger.debug("Found no folder of the temporary path that exists.")
        return self.temp_folder

    def _volume_pair(self, free: int, total: int, unit: str) -> Tuple[Optional[int], Optional[int]]:
        """Keep one pair of volume figures only when it makes sense.

        Args:
            free (int): The free figure.
            total (int): The total figure.
            unit (str): What the figures count.

        Returns:
            Tuple[Optional[int], Optional[int]]: The pair, or ``(None, None)`` when the total is not above 0 or the
            free figure is not within it.
        """
        if total <= 0 or not 0 <= free <= total:
            self.logger.debug("The temporary volume gives no usable %s.", unit)
            return (None, None)
        self.logger.debug("Read the temporary volume: %d of %d %s free.", free, total, unit)
        return (free, total)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_cpu_percent(self) -> Optional[float]:
        """Read the CPU in use.

        Returns:
            Optional[float]: The CPU in use, in percent, or ``None`` when it cannot be read.
        """
        try:
            value = self.cpu_reader()
        except (OSError, RuntimeError, ValueError, TypeError, psutil.Error) as error:
            self.logger.warning("The CPU could not be read: %s.", type(error).__name__)
            return None
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
            self.logger.warning("The CPU figure is not a number of 0 to 100: %s.", type(value).__name__)
            return None
        self.logger.debug("Read the CPU: %.1f percent.", value)
        return float(value)

    def read_memory(self) -> Tuple[Optional[int], Optional[int]]:
        """Read the memory in use and the total.

        Returns:
            Tuple[Optional[int], Optional[int]]: The memory in use and the total, in bytes, or ``(None, None)``.
        """
        try:
            pair = self.memory_reader()
        except (OSError, RuntimeError, ValueError, TypeError, psutil.Error) as error:
            self.logger.warning("The memory could not be read: %s.", type(error).__name__)
            return (None, None)
        if not isinstance(pair, tuple) or len(pair) != 2:
            self.logger.warning("The memory figure is not a pair: %s.", type(pair).__name__)
            return (None, None)
        used, total = pair
        if (
            isinstance(used, bool)
            or isinstance(total, bool)
            or not isinstance(used, int)
            or not isinstance(total, int)
            or total <= 0
            or not 0 <= used <= total
        ):
            self.logger.warning("The memory figures are not whole numbers with 0 <= used <= total.")
            return (None, None)
        self.logger.debug("Read the memory: %d of %d bytes.", used, total)
        return (used, total)

    def read_volume(self) -> Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]:
        """Read the inodes and bytes of the volume that holds the temporary folder.

        Returns:
            Tuple[Optional[int], Optional[int], Optional[int], Optional[int]]: The free inodes, total inodes, free
            bytes and total bytes, a pair ``None`` when it cannot be told.
        """
        unknown = (None, None, None, None)
        try:
            figures = self.volume_reader(self._existing_folder())
        except NotImplementedError:
            self.logger.debug("This system cannot tell the room of the temporary volume.")
            return unknown
        except (OSError, RuntimeError, ValueError, TypeError, psutil.Error) as error:
            self.logger.warning("The temporary volume could not be read: %s.", type(error).__name__)
            return unknown
        if (
            not isinstance(figures, tuple)
            or len(figures) != 4
            or any(isinstance(figure, bool) or not isinstance(figure, int) for figure in figures)
        ):
            self.logger.warning("The temporary volume figures are not four whole numbers: %s.", type(figures).__name__)
            return unknown
        free_inodes, total_inodes, free_bytes, total_bytes = figures
        return (
            *self._volume_pair(free_inodes, total_inodes, "inodes"),
            *self._volume_pair(free_bytes, total_bytes, "bytes"),
        )

    def read(self) -> MachineReading:
        """Read the CPU, the memory and the temporary folder's volume together.

        Returns:
            MachineReading: The reading, each figure ``None`` when it cannot be read.
        """
        used, total = self.read_memory()
        free_inodes, total_inodes, free_bytes, total_bytes = self.read_volume()
        reading = MachineReading(
            cpu_percent=self.read_cpu_percent(),
            memory_used_bytes=used,
            memory_total_bytes=total,
            temp_free_inodes=free_inodes,
            temp_total_inodes=total_inodes,
            temp_free_bytes=free_bytes,
            temp_total_bytes=total_bytes,
        )
        self.logger.debug("Read the machine: cpu %s, memory %s.", reading.cpu_percent, reading.memory_percent())
        return reading
