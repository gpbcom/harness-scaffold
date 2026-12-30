from __future__ import annotations

# Standard library imports
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Mapping, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.interface.adopt.config import AdoptConfig
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureDriverUnloadableError,
    SECaptureUnavailableError,
)
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.scan.enums import ScanPart
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from hscaffold.module.adoption.screen.account.account import ScreenAccounts
from hscaffold.module.adoption.screen.application.application import RunningApplication
from hscaffold.module.adoption.screen.application.factory.factory import RunningApplicationFactory
from hscaffold.module.adoption.screen.coverage.coverage import ScreenCoverage
from hscaffold.module.adoption.screen.drive.drive import ScreenDrive
from hscaffold.module.adoption.screen.exception import SEScreenConfigMissingError, SEScreenError
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from hscaffold.module.adoption.screen.link.link import ScreenLinks
from hscaffold.module.adoption.screen.route.route import ScreenRouteFinder
from hscaffold.module.adoption.screen.view.view import ScreenView
from hscaffold.module.adoption.step.step import AdoptStep


class ScreenStep(AdoptStep):
    """Step of ``adopt`` that finds the screens of the running application (UC-F10-06, FL-F10-02).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.SCREEN``.
        CONFIG_NAME (ClassVar[str]): The name of the configuration file of the project.
        CAPTURED_KINDS (ClassVar[Tuple[InterfaceKind, ...]]): The kinds of interface whose screens are found.
        NO_CREDENTIAL (ClassVar[str]): The cause of the misses of an account without a secret.
        KILLED (ClassVar[str]): The text printed when the application had to be killed.
        MASK (ClassVar[str]): The text that replaces a secret in the application's output.
        FOLDER_PREFIX (ClassVar[str]): The prefix of the temporary capture folder.
        capture (Optional[Callable[[Sequence[CaptureRequest]], Capture]]): Builds the capture, that of the driver
            ``gui.capture.driver`` names when ``None``.
        environment (Optional[Mapping[str, str]]): The environment variables, those of the process when ``None``.
        inventory (Optional[ScreenInventory]): The screens found, ``None`` until a run builds them.
        logger (Logger): Logger instance.

    Notes:
        - A project without a graphical interface is left alone (BR-F10-01).
        - Everything found is proposed, and nothing is invented (BR-F10-05).
        - **Only test accounts are used, and no secret is printed, logged or written** (BR-F10-06).
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.SCREEN
    CONFIG_NAME: ClassVar[str] = "harness.yaml"
    CAPTURED_KINDS: ClassVar[Tuple[InterfaceKind, ...]] = (InterfaceKind.WEB, InterfaceKind.MOBILE)
    NO_CREDENTIAL: ClassVar[str] = "sign-in failed: no credential found for the account"
    KILLED: ClassVar[str] = "The application did not stop in time and was killed."
    MASK: ClassVar[str] = "***"
    FOLDER_PREFIX: ClassVar[str] = "hscaffold-screen-"

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        capture: Optional[Callable[[Sequence[CaptureRequest]], Capture]] = None,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            capture (Optional[Callable[[Sequence[CaptureRequest]], Capture]]): Builds the capture, that of the driver
                ``gui.capture.driver`` names when ``None``.
            environment (Optional[Mapping[str, str]]): The environment variables, those of the process when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(state, console, registry)
        self.capture = capture
        self.environment = environment
        self.inventory: Optional[ScreenInventory] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self) -> Optional[HarnessConfig]:
        """Read the configuration of the project.

        Returns:
            Optional[HarnessConfig]: The configuration, ``None`` when the project has no ``harness.yaml``.
        """
        path = self.state.root / self.CONFIG_NAME
        if not path.exists():
            self.logger.debug("The project has no %s.", self.CONFIG_NAME)
            return None
        config = HarnessConfigFile().load(path)
        self.logger.debug("Read the configuration of the project.")
        return config

    def _adoption(self, gui: GuiConfig) -> Tuple[AdoptConfig, str, str]:
        """Give the adoption settings the application is started with.

        Args:
            gui (GuiConfig): The ``gui`` section.

        Returns:
            Tuple[AdoptConfig, str, str]: The settings, the start command and the address.

        Raises:
            SEScreenConfigMissingError: When ``gui.adopt``, its start command or its address is not given.
        """
        adopt = gui.adopt
        if adopt is None or not adopt.start_command or not adopt.base_url:
            self.logger.error("The settings to start the application are not given.")
            raise SEScreenConfigMissingError(
                "gui.adopt.start-command and gui.adopt.base-url are not both given in harness.yaml.",
                "Give the command that starts the application and the address it answers at.",
            )
        self.logger.debug("Read the adoption settings.")
        return adopt, adopt.start_command, adopt.base_url

    def _build(self, name: str, plugin: type) -> LanguagePack:
        """Build one pack.

        Args:
            name (str): The registered name.
            plugin (type): The class of the pack.

        Returns:
            LanguagePack: The pack.
        """
        self.logger.debug("Building the language pack %s.", name)
        return plugin()

    def _pack(self, name: str, pack: LanguagePack) -> LanguagePack:
        """Give a pack as it is.

        Args:
            name (str): The registered name.
            pack (LanguagePack): The pack.

        Returns:
            LanguagePack: The same pack.
        """
        self.logger.debug("Kept the language pack %s.", name)
        return pack

    def _packs(self) -> List[Tuple[str, LanguagePack]]:
        """List the language packs, those of the scanned languages when there is a scan.

        Returns:
            List[Tuple[str, LanguagePack]]: The pairs of pack id and pack.
        """
        roll: PluginRoll[LanguagePack] = PluginRoll(
            self.registry, RegistryKind.LANGUAGE_PACK, ScanPart.LANGUAGE, self._build
        )
        packs = roll.ask(self._pack)
        if self.state.scan is not None:
            found = {language.id for language in self.state.scan.languages}
            packs = [(name, pack) for name, pack in packs if name in found]
        self.logger.debug("Scanning with %d language packs.", len(packs))
        return packs

    def _routes(self, interfaces: Sequence[InterfaceConfig], retro: str) -> List[FoundScreen]:
        """Find the screens of the interfaces from the routes of the source files.

        Args:
            interfaces (Sequence[InterfaceConfig]): The interfaces whose screens are found.
            retro (str): The retro-specs folder, which is not scanned.

        Returns:
            List[FoundScreen]: The screens of each interface.
        """
        finder = ScreenRouteFinder(self.state.root, self._packs(), skipped=(retro,))
        screens = [screen for interface in interfaces for screen in finder.find(interface)]
        self.logger.info("Found %d screens from the routes.", len(screens))
        return screens

    def _masked(self, output: Sequence[str], adopt: AdoptConfig) -> List[str]:
        """Hide the secrets of the accounts in the output of the application.

        Args:
            output (Sequence[str]): The lines the application printed.
            adopt (AdoptConfig): The adoption settings, which name the accounts.

        Returns:
            List[str]: The lines, each secret replaced by ``MASK``.
        """
        accounts = ScreenAccounts(adopt.accounts, self.environment)
        lines = list(output)
        for account in adopt.accounts:
            secret = accounts.secret(account)
            if secret:
                lines = [line.replace(secret, self.MASK) for line in lines]
        self.logger.debug("Masked the output of %d lines.", len(lines))
        return lines

    def _report_kill(self, application: RunningApplication) -> None:
        """Say that the application had to be killed, when it was.

        Args:
            application (RunningApplication): The application, closed.
        """
        if application.killed:
            self.logger.warning("The application had to be killed.")
            self.console.line(LineKind.WARNING, self.KILLED)
        else:
            self.logger.debug("The application was not killed.")

    def _publish(self, inventory: ScreenInventory, gui: GuiConfig, retro: str) -> None:
        """Write the inventory and the coverage rows, then print the screens found.

        Args:
            inventory (ScreenInventory): The screens found, in their stable order.
            gui (GuiConfig): The ``gui`` section.
            retro (str): The retro-specs folder.
        """
        self.inventory = inventory
        ScreenInventoryFile(self.state.root, retro).write(inventory)
        ScreenCoverage(self.state.root, retro).write(inventory, gui.interfaces)
        ScreenView(self.console).display(inventory)
        self.logger.info("Wrote the %d screens found.", len(inventory.screens))

    async def _linked(
        self, screens: Sequence[FoundScreen], interface: InterfaceConfig, links: ScreenLinks, screens_max: int
    ) -> List[FoundScreen]:
        """Give the screens reached only by a link from ``/`` or from a route screen.

        Args:
            screens (Sequence[FoundScreen]): The screens found from the routes.
            interface (InterfaceConfig): The interface the new screens belong to.
            links (ScreenLinks): The follower of the links.
            screens_max (int): The most screens in all.

        Returns:
            List[FoundScreen]: The new screens, sorted by route, as many as fit below ``screens_max``.
        """
        known = {screen.route for screen in screens}
        paths: List[str] = []
        for route in sorted(known | {"/"}):
            paths.extend(await links.links_of(route))
        fresh = sorted(set(paths) - known)[: max(0, screens_max - len(screens))]
        self.logger.info("Found %d more screens by following links.", len(fresh))
        return [
            FoundScreen(interface=interface.name, kind=interface.kind, route=path, origin=ScreenOrigin.LINK)
            for path in fresh
        ]

    async def _driven(
        self,
        gui: GuiConfig,
        base_url: str,
        interfaces: Sequence[InterfaceConfig],
        screens: Sequence[FoundScreen],
        account: Optional[str],
        folder: Path,
    ) -> Tuple[List[FoundScreen], List[ScreenMiss]]:
        """Drive the screens of each interface with one account.

        Args:
            gui (GuiConfig): The ``gui`` section.
            base_url (str): The address of the application.
            interfaces (Sequence[InterfaceConfig]): The interfaces whose screens are driven.
            screens (Sequence[FoundScreen]): The screens of those interfaces.
            account (Optional[str]): The name of the test account, ``None`` when none is used.
            folder (Path): The temporary folder of the images.

        Returns:
            Tuple[List[FoundScreen], List[ScreenMiss]]: The screens with the states reached, and the misses.
        """
        reached: List[FoundScreen] = []
        misses: List[ScreenMiss] = []
        for interface in interfaces:
            owned = [screen for screen in screens if screen.interface == interface.name]
            if not owned:
                continue
            drive = ScreenDrive(gui, interface, base_url, folder, capture=self.capture, registry=self.registry)
            driven, missed = await drive.drive(owned, account)
            reached.extend(driven)
            misses.extend(missed)
        self.logger.debug("Drove %d screens.", len(reached))
        return reached, misses

    async def _accounted(
        self,
        gui: GuiConfig,
        adopt: AdoptConfig,
        base_url: str,
        interfaces: Sequence[InterfaceConfig],
        screens: Sequence[FoundScreen],
    ) -> Tuple[List[FoundScreen], List[ScreenMiss]]:
        """Drive the screens once, or once per account that has a secret, in a temporary folder.

        Args:
            gui (GuiConfig): The ``gui`` section.
            adopt (AdoptConfig): The adoption settings, which name the accounts.
            base_url (str): The address of the application.
            interfaces (Sequence[InterfaceConfig]): The interfaces whose screens are driven.
            screens (Sequence[FoundScreen]): The screens of those interfaces.

        Returns:
            Tuple[List[FoundScreen], List[ScreenMiss]]: The screens with the states and accounts reached, and the
                misses.
        """
        accounts = ScreenAccounts(adopt.accounts, self.environment)
        reached = list(screens)
        misses: List[ScreenMiss] = []
        folder = Path(tempfile.mkdtemp(prefix=self.FOLDER_PREFIX))
        try:
            if not adopt.accounts:
                reached, misses = await self._driven(gui, base_url, interfaces, reached, None, folder)
            for account in adopt.accounts:
                if accounts.secret(account) is None:
                    self.logger.warning("The account %s has no credential, so it signs in nowhere.", account.name)
                    misses.extend(
                        ScreenMiss(
                            interface=screen.interface,
                            route=screen.route,
                            account=account.name,
                            cause=self.NO_CREDENTIAL,
                        )
                        for screen in reached
                    )
                    continue
                reached, missed = await self._driven(gui, base_url, interfaces, reached, account.name, folder)
                misses.extend(missed)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
            self.logger.debug("Removed the temporary capture folder.")
        return reached, misses

    async def _explore(self, gui: GuiConfig, retro: str) -> None:
        """Find the screens of the declared interfaces, then write and print them.

        Args:
            gui (GuiConfig): The ``gui`` section, which declares an interface.
            retro (str): The retro-specs folder.

        Raises:
            SEScreenError: When a setting is missing, an account is refused or the inventory cannot be written.
            SECaptureUnavailableError: When no tool is available to capture.
        """
        adopt, command, base_url = self._adoption(gui)
        ScreenAccounts(adopt.accounts, self.environment).check()
        interfaces = [interface for interface in gui.interfaces if interface.kind in self.CAPTURED_KINDS]
        skipped = [interface.name for interface in gui.interfaces if interface.kind not in self.CAPTURED_KINDS]
        screens = self._routes(interfaces, retro)
        application = RunningApplicationFactory(command, base_url, self.state.root, adopt.start_timeout_s).create()
        try:
            try:
                await application.initialize()
            except SEScreenError as error:
                self.logger.error("The application did not start: %s.", type(error).__name__)
                ScreenView(self.console).failure(error, self._masked(application.output, adopt))
                self.exit_code = error.EXIT_CODE
                return
            if interfaces:
                timeout_s = (gui.capture if gui.capture else CaptureConfig()).timeout_s
                links = ScreenLinks(base_url, timeout_s)
                screens += await self._linked(screens, interfaces[0], links, adopt.max_screens)
            screens, misses = await self._accounted(gui, adopt, base_url, interfaces, screens)
        finally:
            await application.close()
            self._report_kill(application)
        inventory = ScreenInventory(screens=screens, misses=misses, not_captured=skipped).ordered()
        self._publish(inventory, gui, retro)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Find the screens of the application, or report why they cannot be found."""
        config = self._config()
        if config is None or config.gui is None or not config.gui.is_declared:
            ScreenView(self.console).no_interface()
            self.exit_code = ExitCode.SUCCESS
            self.logger.info("The project has no graphical interface, so no screen is looked for.")
            return
        specs = config.specs if config.specs else SpecsConfig()
        try:
            await self._explore(config.gui, specs.retro.folder)
        except SEScreenError as error:
            self.logger.error("The screens cannot be found: %s.", type(error).__name__)
            ScreenView(self.console).failure(error, ())
            self.exit_code = error.EXIT_CODE
        except (SECaptureUnavailableError, SECaptureDriverUnknownError, SECaptureDriverUnloadableError) as error:
            self.logger.error("The screens cannot be captured: %s.", type(error).__name__)
            ScreenView(self.console).failure(SEScreenError(error.cause, error.action), ())
            self.exit_code = error.EXIT_CODE
