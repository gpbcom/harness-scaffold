from __future__ import annotations

# Standard library imports
import asyncio
import importlib.util
import json
import logging
import os
import re
import shutil
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.packaging.marketplace.agent.agent import AgentPluginManifest
from hscaffold.model.core.packaging.marketplace.catalogue.catalogue import MarketplaceCatalogue
from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest
from hscaffold.model.core.packaging.marketplace.mcp.mcp import McpDocument


class PluginCheck:
    """Check of the built plugin against what one tool documents, and with the tool's own plugin check.

    Attributes:
        REQUIRED (Tuple[str, ...]): Keys a manifest must hold, not blank.
        NAME (re.Pattern[str]): Pattern of a plugin name.
        INSTALL_SKILL (str): Name of the install skill.
        SETUP_SKILL (str): Name of the setup skill.
        SKILLS (Tuple[str, ...]): Names of the only skills of the bundle.
        SERVER (str): Name of the only MCP server of the plugin.
        SERVER_COMMAND (str): Program that starts that server.
        SERVER_ARGS (Tuple[str, ...]): Arguments of that program.
        SCRIPT (str): Path of the install script in the install skill.
        SETTINGS (str): Path of the settings of that script in the install skill.
        SETTINGS_KEYS (Tuple[str, ...]): Keys those settings must hold, each a text that is not blank.
        CHECKSUM (re.Pattern[str]): Pattern of a SHA-256 checksum in a text.
        HOOKS (Tuple[str, ...]): Names at the top of a plugin that would give it hooks.
        TIMEOUT_S (int): Longest time the tool's own check may take.
        FRONT_MATTER (re.Pattern[str]): Pattern of a leading front matter block.
        SKILL_NAME (re.Pattern[str]): Pattern of the name line of a front matter block.
        SKILL_DESCRIPTION (re.Pattern[str]): Pattern of the description line of a front matter block.
        tool (str): Name of the AI coding tool.
        folder (Path): Folder of the plugin.
        version (str): Version of the engine, stripped.
        layout (ToolLayout): Where the tool expects the parts of a plugin.
        logger (Logger): Logger of the check.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/marketplaces/check.py``), and
          is never imported as a package.
        - The tool's own check is a ``FixedCommand``, run without a shell and bounded by ``TIMEOUT_S``.
    """

    REQUIRED: ClassVar[Tuple[str, ...]] = ("name", "version", "description")
    NAME: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
    INSTALL_SKILL: ClassVar[str] = "hscaffold-install"
    SETUP_SKILL: ClassVar[str] = "hscaffold-setup"
    SKILLS: ClassVar[Tuple[str, ...]] = ("hscaffold-install", "hscaffold-setup")
    SERVER: ClassVar[str] = "hscaffold"
    SERVER_COMMAND: ClassVar[str] = "hscaffold"
    SERVER_ARGS: ClassVar[Tuple[str, ...]] = ("mcp", "serve")
    SCRIPT: ClassVar[str] = "scripts/wheel.py"
    SETTINGS: ClassVar[str] = "scripts/wheel.json"
    SETTINGS_KEYS: ClassVar[Tuple[str, ...]] = ("distribution", "sha256", "url", "version", "wheel")
    CHECKSUM: ClassVar[re.Pattern[str]] = re.compile(r"\b[0-9a-f]{64}\b")
    HOOKS: ClassVar[Tuple[str, ...]] = ("hooks", "hooks.json")
    TIMEOUT_S: ClassVar[int] = 120
    FRONT_MATTER: ClassVar[re.Pattern[str]] = re.compile(r"\A---\n(?P<block>(?:(?!---$).*\n)*?)---$", re.MULTILINE)
    SKILL_NAME: ClassVar[re.Pattern[str]] = re.compile(r"^name:[ \t]*(?P<name>\S.*?)[ \t]*$", re.MULTILINE)
    SKILL_DESCRIPTION: ClassVar[re.Pattern[str]] = re.compile(r"^description:[ \t]*\S", re.MULTILINE)

    def __init__(
        self, tool: str, folder: Path, version: str, layout: ToolLayout, logger: Optional[Logger] = None
    ) -> None:
        """Create the check of one plugin.

        Args:
            tool (str): Name of the AI coding tool.
            folder (Path): Folder of the plugin, inside the folder of the bundle.
            version (str): Version of the engine.
            layout (ToolLayout): Where the tool expects the parts of a plugin.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.tool = tool
        self.folder = folder
        self.version = version.strip()
        self.layout = layout
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_object(self, path: Path, label: str, problems: List[str]) -> Optional[Dict[str, JsonValue]]:
        """Read one JSON object of the plugin.

        Args:
            path (Path): Path of the file.
            label (str): What the file is, for the problem.
            problems (List[str]): Problems found, completed when the file cannot be read.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, ``None`` when there is none to read.
        """
        if not path.is_file():
            problems.append(f"The {label} {path} is missing.")
            return None
        try:
            content: JsonValue = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError) as error:
            self.logger.debug("Cannot read %s: %s.", path, type(error).__name__)
            problems.append(f"The {label} {path} cannot be read as JSON.")
            return None
        if not isinstance(content, dict):
            problems.append(f"The {label} {path} is not a JSON object.")
            return None
        self.logger.debug("Read the %s %s.", label, path)
        return content

    def _reason(self, error: Union[ValidationError, SEInvalidModelException]) -> str:
        """Say in a few words why a model refused a document.

        Args:
            error (Union[ValidationError, SEInvalidModelException]): What the model raised.

        Returns:
            str: The keys refused, or the name of the exception.
        """
        if isinstance(error, ValidationError):
            keys = ", ".join(sorted(".".join(str(part) for part in item["loc"]) for item in error.errors()))
            self.logger.debug("The model refused the keys %s.", keys)
            return f"refused keys '{keys}'"
        self.logger.debug("The model raised %s.", type(error).__name__)
        return type(error).__name__

    def _manifest_problems(self, manifest: Dict[str, JsonValue], problems: List[str]) -> None:
        """Check the content of the manifest.

        Args:
            manifest (Dict[str, JsonValue]): Content of the manifest.
            problems (List[str]): Problems found, completed by this check.

        Notes:
            - A missing key or a bad name is reported alone, without the refusal of the model it also causes.
            - A tool with an onboarding skill reads the agent-plugins manifest, which names that skill.
        """
        blank: List[str] = []
        for key in self.REQUIRED:
            value = manifest.get(key)
            if value is None or (isinstance(value, str) and not value.strip()):
                blank.append(key)
        problems.extend(f"The manifest key '{key}' is missing or blank." for key in blank)
        name = manifest.get("name")
        bad_name = isinstance(name, str) and "name" not in blank and not self.NAME.fullmatch(name.strip())
        if bad_name:
            problems.append(f"The manifest name {name!r} is not kebab-case.")
        if not blank and not bad_name:
            model = AgentPluginManifest if self.layout.onboarding else PluginManifest
            try:
                parsed = model.model_validate(manifest)
            except (ValidationError, SEInvalidModelException) as error:
                problems.append(f"The manifest is not a valid plugin manifest ({self._reason(error)}).")
            else:
                if isinstance(parsed, AgentPluginManifest) and parsed.onboarding_skill != self.layout.onboarding:
                    problems.append(f"The manifest does not name the onboarding skill {self.layout.onboarding!r}.")
        version = manifest.get("version")
        if isinstance(version, str) and "version" not in blank and version.strip() != self.version:
            problems.append(f"The manifest version {version!r} is not the engine's {self.version!r}.")
        self.logger.debug("Checked the manifest of %s.", self.tool)

    def _mcp_problems(self, problems: List[str]) -> None:
        """Check the MCP file of the plugin.

        Args:
            problems (List[str]): Problems found, completed by this check.

        Notes:
            - The file is read by its documented key ``mcpServers`` alone.
        """
        path = self.folder / self.layout.mcp
        content = self._read_object(path, "MCP file", problems)
        if content is None:
            return
        try:
            document = McpDocument.model_validate(content, by_alias=True, by_name=False)
        except (ValidationError, SEInvalidModelException) as error:
            problems.append(f"The MCP file {path} is not a valid MCP file ({self._reason(error)}).")
            return
        servers = {entry.name: (entry.server.command, tuple(entry.server.args)) for entry in document.mcp_servers}
        if servers != {self.SERVER: (self.SERVER_COMMAND, self.SERVER_ARGS)}:
            started = " ".join((self.SERVER_COMMAND, *self.SERVER_ARGS))
            problems.append(
                f"The MCP file {path} does not declare only the server '{self.SERVER}', started as '{started}'."
            )
        self.logger.debug("Checked the MCP file of %s.", self.tool)

    def _skill_problems(self, skill: Path, problems: List[str]) -> None:
        """Check one skill folder.

        Args:
            skill (Path): Folder of the skill.
            problems (List[str]): Problems found, completed by this check.
        """
        source = skill / "SKILL.md"
        if not source.is_file():
            problems.append(f"The skill folder {skill} has no SKILL.md.")
            return
        try:
            text = source.read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            self.logger.debug("Cannot read %s: %s.", source, type(error).__name__)
            problems.append(f"The skill {source} cannot be read.")
            return
        matter = self.FRONT_MATTER.match(text)
        block = matter.group("block") if matter else ""
        name = self.SKILL_NAME.search(block)
        if name is None or self.SKILL_DESCRIPTION.search(block) is None:
            problems.append(f"The skill {source} has no front matter with a name and a description.")
        elif name.group("name") != skill.name:
            problems.append(f"The skill {source} is not named {skill.name}.")
        if "{{" in text:
            problems.append(f"The skill {source} keeps a placeholder.")
        self.logger.debug("Checked the skill %s.", skill.name)

    def _settings(self, path: Path) -> Optional[Dict[str, str]]:
        """Read the settings of the install script.

        Args:
            path (Path): Path of the settings.

        Returns:
            Optional[Dict[str, str]]: Each expected key with its value stripped, ``None`` when the file is missing,
                is not a JSON object or lacks a text for one of the keys.
        """
        if not path.is_file():
            self.logger.debug("There are no settings %s.", path)
            return None
        try:
            content: JsonValue = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError) as error:
            self.logger.debug("Cannot read %s: %s.", path, type(error).__name__)
            return None
        if not isinstance(content, dict):
            self.logger.debug("The settings %s are not a JSON object.", path)
            return None
        settings: Dict[str, str] = {}
        for key in self.SETTINGS_KEYS:
            value = content.get(key)
            if not isinstance(value, str) or not value.strip():
                self.logger.debug("The settings %s give no %s.", path, key)
                return None
            settings[key] = value.strip()
        self.logger.debug("Read the settings %s.", path)
        return settings

    def _checksum(self, source: Path, problems: List[str]) -> Optional[str]:
        """Read the checksum the install skill carries.

        Args:
            source (Path): The ``SKILL.md`` of the install skill.
            problems (List[str]): Problems found, completed when the skill carries no checksum.

        Returns:
            Optional[str]: The first checksum of the text, ``None`` when there is none to read.

        Notes:
            - A skill that is missing or cannot be read is reported by the check of the skill, not here.
        """
        if not source.is_file():
            self.logger.debug("There is no skill %s.", source)
            return None
        try:
            text = source.read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            self.logger.debug("Cannot read %s: %s.", source, type(error).__name__)
            return None
        match = self.CHECKSUM.search(text)
        if match is None:
            problems.append(f"The install skill {source} carries no SHA-256 checksum.")
            return None
        self.logger.debug("Read the checksum of %s.", source)
        return match.group(0)

    def _install_problems(self, skill: Path, problems: List[str]) -> None:
        """Check what the install skill needs to install the engine.

        Args:
            skill (Path): Folder of the install skill.
            problems (List[str]): Problems found, completed by this check.

        Notes:
            - The checksum is carried twice, by the skill and by the settings, and the two must agree (NFR-SEC-09).
        """
        script = skill / self.SCRIPT
        if not script.is_file():
            problems.append(f"The install script {script} is missing.")
        path = skill / self.SETTINGS
        settings = self._settings(path)
        if settings is None:
            problems.append(f"The install settings {path} are missing or invalid.")
        checksum = self._checksum(skill / "SKILL.md", problems)
        if settings is None:
            return
        if checksum is not None and settings["sha256"] != checksum:
            problems.append(f"The install settings {path} carry another checksum than the install skill.")
        if settings["version"] != self.version:
            problems.append(
                f"The install settings {path} name the version {settings['version']!r}, "
                f"not the engine's {self.version!r}."
            )
        self.logger.debug("Checked the install skill of %s.", self.tool)

    def _skills_problems(self, problems: List[str]) -> None:
        """Check the skills folder.

        Args:
            problems (List[str]): Problems found, completed by this check.

        Notes:
            - A skill that is not of the bundle is reported alone, its content left unread.
        """
        skills = self.folder / self.layout.skills
        if not skills.is_dir():
            problems.append(f"The skills folder {skills} is missing.")
            return
        for skill in sorted(path for path in skills.iterdir() if path.is_dir()):
            if skill.name in self.SKILLS:
                self._skill_problems(skill, problems)
            else:
                problems.append(f"The skill {skill.name} is not a skill of the bundle.")
        if not (skills / self.SETUP_SKILL).is_dir():
            problems.append(f"The setup skill {self.SETUP_SKILL} is missing from {skills}.")
        if (skills / self.INSTALL_SKILL).is_dir():
            self._install_problems(skills / self.INSTALL_SKILL, problems)
        else:
            problems.append(f"The install skill {self.INSTALL_SKILL} is missing from {skills}.")
        self.logger.debug("Checked the skills of %s.", self.tool)

    def _catalogue_problems(self, manifest: Optional[Dict[str, JsonValue]], problems: List[str]) -> None:
        """Check the marketplace catalogue, when the tool has one.

        Args:
            manifest (Optional[Dict[str, JsonValue]]): Content of the manifest, ``None`` when it cannot be read.
            problems (List[str]): Problems found, completed by this check.

        Notes:
            - A catalogue lists one plugin, compared only when the manifest gives a name and a version.
        """
        if not self.layout.catalogue:
            return
        path = self.folder.parent / self.layout.catalogue
        content = self._read_object(path, "catalogue", problems)
        if content is None:
            return
        try:
            catalogue = MarketplaceCatalogue.model_validate(content)
        except (ValidationError, SEInvalidModelException) as error:
            problems.append(f"The catalogue {path} is not a valid marketplace catalogue ({self._reason(error)}).")
            return
        if len(catalogue.plugins) != 1:
            problems.append(f"The catalogue {path} lists {len(catalogue.plugins)} plugins, not one.")
            return
        name = manifest.get("name") if manifest else None
        version = manifest.get("version") if manifest else None
        if isinstance(name, str) and isinstance(version, str) and name.strip() and version.strip():
            listed = {(entry.name, entry.version) for entry in catalogue.plugins}
            if (name.strip(), version.strip()) not in listed:
                problems.append(f"The catalogue {path} does not list the plugin {name!r} at version {version!r}.")
        self.logger.debug("Checked the catalogue of %s.", self.tool)

    def _forbidden_problems(self, problems: List[str]) -> None:
        """Check that the plugin holds neither hooks nor programs.

        Args:
            problems (List[str]): Problems found, completed by this check.
        """
        for name in self.HOOKS:
            path = self.folder / name
            if path.exists():
                problems.append(f"The plugin holds hooks: {path}.")
        programs = self.folder / "bin"
        if programs.is_dir():
            problems.append(f"The plugin holds a top-level bin folder {programs}.")
        self.logger.debug("Looked for hooks and programs in the plugin of %s.", self.tool)

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self) -> List[str]:
        """Check the plugin against what the tool documents.

        Returns:
            List[str]: One sentence per problem, empty when the plugin passes.
        """
        found: List[str] = []
        try:
            if not self.folder.is_dir():
                return [f"The plugin folder {self.folder} is missing."]
            manifest = self._read_object(self.folder / self.layout.manifest, "manifest", found)
            if manifest is not None:
                self._manifest_problems(manifest, found)
            onboarding = self.folder / self.layout.onboarding
            if self.layout.onboarding and not onboarding.is_file():
                found.append(f"The onboarding skill {onboarding} is missing.")
            self._mcp_problems(found)
            self._skills_problems(found)
            self._catalogue_problems(manifest, found)
            self._forbidden_problems(found)
        except OSError as error:
            self.logger.warning("Cannot read the plugin %s: %s.", self.folder, type(error).__name__)
            found.append(f"The plugin {self.folder} cannot be read.")
        self.logger.info("Found %d problems in the plugin of %s.", len(found), self.tool)
        return found

    def own_check(self) -> Optional[bool]:
        """Run the tool's own plugin check, where it has one, as a ``FixedCommand`` in the working folder.

        Returns:
            Optional[bool]: Whether the check passed, ``None`` when there is no check to run.

        Notes:
            - The exit code decides, and the merged output is only logged.
            - A check that cannot start or runs past ``TIMEOUT_S`` fails, and its program is killed.
        """
        command = self.layout.validator.split()
        program = shutil.which(command[0]) if command else None
        if program is None:
            self.logger.info("No own check for %s can run, so only the documented format was checked.", self.tool)
            return None
        fixed = FixedCommandFactory([program, *command[1:], str(self.folder)], Path.cwd()).create()
        try:
            asyncio.run(asyncio.wait_for(fixed.execute(), self.TIMEOUT_S))
        except (SEFixedCommandUnstartable, TimeoutError) as error:
            self.logger.warning("The own check of %s did not finish: %s.", self.tool, type(error).__name__)
            return False
        result = fixed.result
        if result is None or result.exit_code != 0:
            self.logger.warning("The own check of %s failed: %s", self.tool, "" if result is None else result.output)
            return False
        self.logger.info("The own check of %s passed.", self.tool)
        return True

    def passes(self) -> bool:
        """Tell whether the plugin passes both checks.

        Returns:
            bool: ``True`` when there is no problem and the own check did not fail.
        """
        return not self.problems() and self.own_check() is not False

    @staticmethod
    def main() -> int:
        """Check the one plugin for every tool, as the environment names the inputs.

        Returns:
            int: 0 when the plugin passes for every tool, 1 when it fails for one or an input cannot be read, 2 when the
                marketplace folder does not exist.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
            - The own check of a tool runs only when the plugin has no problem for it.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        logger = getLogger(__name__)
        script = Path(__file__).resolve().parent / "plugin.py"
        spec = importlib.util.spec_from_file_location("plugin", script)
        if spec is None or spec.loader is None or not script.is_file():
            logger.error("The script %s cannot be loaded.", script)
            sys.stdout.write("The plugin script is missing.\n")
            return 1
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        builder = module.MarketplacePlugin
        checks: List[PluginCheck] = []
        try:
            version: str = builder.version_of(Path(os.environ.get("HSCAFFOLD_PYPROJECT") or builder.PYPROJECT))
            folder = Path(os.environ.get("HSCAFFOLD_MARKETPLACE_FOLDER") or builder.PLUGIN_FOLDER)
            if not folder.is_dir():
                logger.error("The marketplace folder %s does not exist.", folder)
                sys.stdout.write("The marketplace folder does not exist.\n")
                return 2
            tools: List[str] = builder.tools()
            for tool in tools:
                layout: ToolLayout = builder(version, Path(builder.CHECKSUMS)).layout(tool)
                checks.append(PluginCheck(tool, folder / builder.PROGRAM, version, layout))
        except (OSError, ValueError, ValidationError, SEInvalidModelException) as error:
            logger.error("Cannot read the version or a tool layout: %s.", type(error).__name__)
            sys.stdout.write("The project file or a tool layout cannot be read.\n")
            return 1
        status = 0
        for check in checks:
            problems = check.problems()
            if problems:
                sys.stdout.write("".join(f"{check.tool}: {problem}\n" for problem in problems))
                status = 1
                continue
            own = check.own_check()
            answer = "none" if own is None else ("passed" if own else "failed")
            sys.stdout.write(f"{check.tool}: passed (own check: {answer})\n")
            if own is False:
                status = 1
        logger.info("Checked the plugin for %d tools.", len(checks))
        return status


if __name__ == "__main__":
    sys.exit(PluginCheck.main())
