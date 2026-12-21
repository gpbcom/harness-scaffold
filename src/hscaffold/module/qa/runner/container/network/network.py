from __future__ import annotations

# Standard library imports
import asyncio
import json
import os
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.qa.runner.exception import SEQaRunnerEgressFailed


class RunnerNetwork(AsyncRunnable):
    """The internal network of one run, which has no route out, and the address of its gateway.

    Attributes:
        CREATE_TIMEOUT_S (ClassVar[float]): Seconds to wait for a runtime command.
        runtime (Sequence[str]): The head of the command line, the container runtime.
        name (str): The name of the network.
        credential_variables (Sequence[str]): The variables removed from the environment of the runtime.
        gateway (str): The address of the host on the network, empty until ``initialize``.
        created (bool): True once the network exists and ``close`` must remove it.
        logger (Logger): The logger of the network.

    Notes:
        - **The network is created with ``--internal``: a container on it reaches the host's gateway and nothing else.**
        - The egress proxy listens on the gateway, so it is the only way out.
    """

    CREATE_TIMEOUT_S: ClassVar[float] = 60.0

    def __init__(
        self,
        runtime: Sequence[str],
        name: str,
        credential_variables: Sequence[str] = (),
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the network object.

        Args:
            runtime (Sequence[str]): The head of the command line, the container runtime.
            name (str): The name of the network.
            credential_variables (Sequence[str]): The variables removed from the environment of the runtime.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.runtime = runtime
        self.name = name
        self.credential_variables = credential_variables
        self.gateway = ""
        self.created = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _environment(self) -> Dict[str, str]:
        """Build the environment of a runtime command, without any credential variable.

        Returns:
            Dict[str, str]: The environment of the process.
        """
        refused = set(self.credential_variables)
        environment = {name: value for name, value in os.environ.items() if name not in refused}
        self.logger.debug("Kept %d variables for the runtime command.", len(environment))
        return environment

    def _read_gateway(self, text: str) -> str:
        """Read the gateway of a network from the JSON of ``network inspect``.

        Args:
            text (str): The output of the inspection, from Docker or Podman.

        Returns:
            str: The gateway address, empty when none is found.
        """
        try:
            document = json.loads(text)
        except ValueError:
            self.logger.warning("The inspection of the network %s is not JSON.", self.name)
            return ""
        entry = document[0] if isinstance(document, list) and document else {}
        if not isinstance(entry, dict):
            return ""
        configs = (entry.get("IPAM") or {}).get("Config") or entry.get("subnets") or []
        for config in configs:
            if isinstance(config, dict):
                gateway = config.get("Gateway") or config.get("gateway")
                if isinstance(gateway, str) and gateway:
                    return gateway
        self.logger.warning("The network %s names no gateway.", self.name)
        return ""

    async def _command(self, *arguments: str) -> Tuple[int, str]:
        """Run one runtime command and read its output.

        Args:
            *arguments (str): The arguments after the runtime.

        Returns:
            Tuple[int, str]: The exit code and the standard output, ``(-1, "")`` when it cannot start or times out.
        """
        try:
            process = await asyncio.create_subprocess_exec(
                *self.runtime,
                *arguments,
                env=self._environment(),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )
            output, _ = await asyncio.wait_for(process.communicate(), self.CREATE_TIMEOUT_S)
        except (OSError, TimeoutError) as error:
            self.logger.warning("The runtime command %s failed: %s.", arguments[0], type(error).__name__)
            return -1, ""
        self.logger.debug("The runtime command %s ended with %s.", arguments[:2], process.returncode)
        return int(process.returncode if process.returncode is not None else -1), output.decode("utf-8", "replace")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Create the internal network and read its gateway.

        Raises:
            SEQaRunnerEgressFailed: If the network cannot be created or has no gateway.
        """
        code, _ = await self._command("network", "create", "--internal", self.name)
        if code != 0:
            self.logger.error("The network %s was not created, exit code %d.", self.name, code)
            raise SEQaRunnerEgressFailed(
                f"The internal network {self.name} was not created.",
                "Check that the container runtime is running and run again.",
            )
        self.created = True
        code, text = await self._command("network", "inspect", self.name)
        self.gateway = self._read_gateway(text) if code == 0 else ""
        if not self.gateway:
            self.logger.error("The network %s has no readable gateway.", self.name)
            raise SEQaRunnerEgressFailed(
                f"The internal network {self.name} has no gateway.",
                "Check the network with the container runtime and run again.",
            )
        self.logger.info("Created the internal network %s with the gateway %s.", self.name, self.gateway)

    async def run(self) -> None:
        """Do nothing: the network only exists while the run lasts."""
        self.logger.debug("The network %s needs no work.", self.name)

    async def close(self) -> None:
        """Remove the network, safely at any point."""
        if not self.created:
            self.logger.debug("No network %s to remove.", self.name)
            return
        code, _ = await self._command("network", "rm", self.name)
        if code != 0:
            self.logger.warning("The network %s was not removed, exit code %d.", self.name, code)
            return
        self.created = False
        self.logger.info("Removed the network %s.", self.name)
