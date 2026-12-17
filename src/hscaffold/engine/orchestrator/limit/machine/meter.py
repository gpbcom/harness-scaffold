from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, ClassVar, Optional, Tuple

# Third-party imports
import psutil

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.reading import MachineReading


class MachineMeter:
    """Reads the CPU and the memory of the machine on Windows, macOS and Linux, through psutil.

    Attributes:
        CPU_SAMPLE_INTERVAL_S (ClassVar[float]): How long the default CPU reader samples, in seconds.
        cpu_reader (Callable[[], float]): Gives the CPU in use, in percent.
        memory_reader (Callable[[], Tuple[int, int]]): Gives the memory in use and the total, in bytes.
        logger (Logger): The logger of the meter.

    Notes:
        - Reading the machine costs no model call (UC-F5-10).
        - A figure that cannot be read is ``None``, which the report prints as ``not known``.
    """

    CPU_SAMPLE_INTERVAL_S: ClassVar[float] = 0.1

    def __init__(
        self,
        cpu_reader: Optional[Callable[[], float]] = None,
        memory_reader: Optional[Callable[[], Tuple[int, int]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the meter.

        Args:
            cpu_reader (Optional[Callable[[], float]]): Gives the CPU in use, in percent; psutil's when ``None``.
            memory_reader (Optional[Callable[[], Tuple[int, int]]]): Gives the memory in use and the total, in bytes;
                psutil's when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.cpu_reader = cpu_reader if cpu_reader else self._default_cpu
        self.memory_reader = memory_reader if memory_reader else self._default_memory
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

    def read(self) -> MachineReading:
        """Read the CPU and the memory together.

        Returns:
            MachineReading: The reading, each figure ``None`` when it cannot be read.
        """
        used, total = self.read_memory()
        reading = MachineReading(cpu_percent=self.read_cpu_percent(), memory_used_bytes=used, memory_total_bytes=total)
        self.logger.debug("Read the machine: cpu %s, memory %s.", reading.cpu_percent, reading.memory_percent())
        return reading
