from __future__ import annotations

# Standard library imports
import json
import logging
import os
import re
import shutil
import sys
import tomllib
from logging import Logger, getLogger
from pathlib import Path
from string import Template
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
import hscaffold
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.core.packaging.marketplace.agent.agent import AgentPluginManifest
from hscaffold.model.core.packaging.marketplace.catalogue.catalogue import MarketplaceCatalogue
from hscaffold.model.core.packaging.marketplace.catalogue.owner.owner import MarketplaceOwner
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry
from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest
from hscaffold.model.core.packaging.marketplace.mcp.entry.entry import McpServerEntry
from hscaffold.model.core.packaging.marketplace.mcp.mcp import McpDocument
from hscaffold.model.core.packaging.marketplace.server.server import McpServer
from hscaffold.model.core.packaging.marketplace.skill.skill import PluginSkill


class MarketplacePlugin:
    """The one plugin bundle of the engine, for Claude desktop and ChatGPT desktop.

    Attributes:
        PROGRAM (str): Name of the program, of the plugin and of its folder.
        DISTRIBUTION (str): Name of the Python distribution the install skill installs.
        REPOSITORY (str): Address of the source repository.
        LICENCE (str): Licence of the plugin.
        OWNER (str): Owner of the marketplace catalogue.
        DESCRIPTION (str): What the plugin does.
        WHEEL (str): File name of the wheel of a release, with its version to fill.
        RELEASE_URL (str): Address of the files of a release, with its version to fill.
        TOOLS_NAME (str): File name of the layouts of the tools, beside this file.
        INSTALL_TEMPLATE (str): File name of the install skill template.
        SETUP_TEMPLATE (str): File name of the setup skill template.
        SCRIPT_NAME (str): File name of the script that installs the wheel.
        SETTINGS_NAME (str): File name of the settings of that script.
        INSTALL_SKILL (str): Name of the install skill.
        SETUP_SKILL (str): Name of the setup skill.
        ENGINE_FOLDER (str): Folder beside the install script that receives the engine files it imports.
        ENGINE_FILES (Tuple[str, ...]): Files of the ``hscaffold`` package the install script needs, relative to it.
        SERVER (str): Name of the MCP server of the plugin.
        SERVER_COMMAND (str): Program that starts the MCP server.
        SERVER_ARGS (Tuple[str, ...]): Arguments of that program.
        PLUGIN_FOLDER (str): Default folder of the bundle, relative to the working folder.
        CHECKSUMS (str): Default checksum file of the release, relative to the working folder.
        PYPROJECT (str): Default project file, relative to the working folder.
        FRONT_MATTER (re.Pattern[str]): Pattern of a leading front matter block holding a name and a description.
        SHA256_PATTERN (re.Pattern[str]): Pattern of a SHA-256 checksum in hexadecimal.
        version (str): Version of the engine, stripped.
        checksums_file (Path): Checksum file of the release.
        tools_file (Path): Path of the layouts of the tools.
        templates_folder (Path): Folder of the skill templates and of the install script.
        logger (Logger): Logger of the plugin.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/marketplaces/plugin.py``), and
          is never imported as a package.
        - Running it again on the same inputs writes the same bytes.
        - The bundle holds no hook, no program and no command skill.
    """

    PROGRAM: ClassVar[str] = "hscaffold"
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    REPOSITORY: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold"
    LICENCE: ClassVar[str] = "Apache-2.0"
    OWNER: ClassVar[str] = "gpbcom"
    DESCRIPTION: ClassVar[str] = "Installs the Harness-Scaffold engine and sets a project up from the chat."
    WHEEL: ClassVar[str] = "harness_scaffold-{version}-py3-none-any.whl"
    RELEASE_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/releases/download/v{version}"
    TOOLS_NAME: ClassVar[str] = "tools.json"
    INSTALL_TEMPLATE: ClassVar[str] = "install.md.template"
    SETUP_TEMPLATE: ClassVar[str] = "setup.md.template"
    SCRIPT_NAME: ClassVar[str] = "wheel.py"
    SETTINGS_NAME: ClassVar[str] = "wheel.json"
    INSTALL_SKILL: ClassVar[str] = "hscaffold-install"
    SETUP_SKILL: ClassVar[str] = "hscaffold-setup"
    ENGINE_FOLDER: ClassVar[str] = "hscaffold"
    ENGINE_FILES: ClassVar[Tuple[str, ...]] = (
        "__init__.py",
        "core/__init__.py",
        "core/packaging/__init__.py",
        "core/packaging/download/__init__.py",
        "core/packaging/download/download.py",
        "core/packaging/download/factory/__init__.py",
        "core/packaging/download/factory/factory.py",
        "core/packaging/process/__init__.py",
        "core/packaging/process/factory/__init__.py",
        "core/packaging/process/factory/factory.py",
        "core/packaging/process/process.py",
        "core/runnable/__init__.py",
        "core/runnable/asynchronous.py",
        "core/runnable/base.py",
        "core/runnable/factory/__init__.py",
        "core/runnable/factory/factory.py",
        "core/runnable/synchronous.py",
    )
    SERVER: ClassVar[str] = "hscaffold"
    SERVER_COMMAND: ClassVar[str] = "hscaffold"
    SERVER_ARGS: ClassVar[Tuple[str, ...]] = ("mcp", "serve")
    PLUGIN_FOLDER: ClassVar[str] = "build/marketplaces"
    CHECKSUMS: ClassVar[str] = "release/SHA256SUMS"
    PYPROJECT: ClassVar[str] = "pyproject.toml"
    FRONT_MATTER: ClassVar[re.Pattern[str]] = re.compile(
        r"\A---\n"
        r"(?=(?:(?!---$).*\n)*?name:[ \t]*(?P<name>\S.*?)[ \t]*$)"
        r"(?=(?:(?!---$).*\n)*?description:[ \t]*\S)"
        r"(?:(?!---$).*\n)*?---$",
        re.MULTILINE,
    )
    SHA256_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"[0-9a-fA-F]{64}")

    def __init__(
        self,
        version: str,
        checksums: Path,
        tools: Optional[Path] = None,
        templates: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the bundle of one version of the engine.

        Args:
            version (str): Version of the engine.
            checksums (Path): Checksum file of the release, its ``SHA256SUMS``.
            tools (Optional[Path]): Path of the layouts of the tools, the one beside this file when ``None``.
            templates (Optional[Path]): Folder of the templates and the script, the one of this file when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.version = version.strip()
        self.checksums_file = checksums
        self.tools_file = tools if tools is not None else Path(__file__).resolve().parent / self.TOOLS_NAME
        self.templates_folder = templates if templates is not None else Path(__file__).resolve().parent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _checked(self, source: Path, text: str, name: str) -> PluginSkill:
        """Check one filled skill and make its model.

        Args:
            source (Path): File the skill comes from.
            text (str): Filled text of the skill.
            name (str): Name the front matter of the skill must give.

        Returns:
            PluginSkill: The skill.

        Raises:
            ValueError: When the front matter is missing, names another skill or a placeholder is left.
            SEInvalidPluginSkillException: When the name is not kebab-case.
        """
        match = self.FRONT_MATTER.match(text)
        if match is None:
            self.logger.error("The skill %s has no front matter with a name and a description.", source)
            raise ValueError(f"The skill {source} has no front matter with a name and a description.")
        if match.group("name") != name:
            self.logger.error("The skill %s is not named %s.", source, name)
            raise ValueError(f"The skill {source} is not named {name}.")
        if "{{" in text or "$" in text:
            self.logger.error("The skill %s keeps a placeholder.", source)
            raise ValueError(f"The skill {source} keeps a placeholder.")
        self.logger.debug("Read the skill %s.", name)
        return PluginSkill(name=name, text=text)

    def _filled_skill(self, template_name: str, name: str) -> PluginSkill:
        """Fill one skill from its template.

        Args:
            template_name (str): File name of the template, in the templates folder.
            name (str): Name of the skill.

        Returns:
            PluginSkill: The skill.

        Raises:
            FileNotFoundError: When the template or the checksum file does not exist.
            ValueError: When the template holds an unknown or malformed placeholder, or is not the skill.
        """
        source = self.templates_folder / template_name
        if not source.is_file():
            self.logger.error("The template %s does not exist.", source)
            raise FileNotFoundError(f"The template {source} does not exist.")
        values = {
            "version": self.version,
            "distribution": self.DISTRIBUTION,
            "sha256": self.checksum(),
            "url": self.url(),
            "wheel": self.wheel(),
        }
        try:
            text = Template(source.read_text(encoding="utf-8")).substitute(values)
        except (KeyError, ValueError) as error:
            self.logger.error("The template %s holds an unknown or malformed placeholder.", source)
            raise ValueError(f"The template {source} holds an unknown or malformed placeholder.") from error
        self.logger.debug("Filled the template %s.", source)
        return self._checked(source, text, name)

    def _write_bytes(self, path: Path, content: bytes) -> None:
        """Write one file of the bundle.

        Args:
            path (Path): Path of the file, its parents created.
            content (bytes): Content of the file.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self.logger.debug("Wrote %s.", path)

    def _engine_files(self) -> Dict[str, bytes]:
        """Read the engine files the install script imports, from the imported ``hscaffold`` package.

        Returns:
            Dict[str, bytes]: The content of each file of ``ENGINE_FILES``, by its path in the package.

        Raises:
            FileNotFoundError: When a file of ``ENGINE_FILES`` does not exist.
        """
        package = Path(hscaffold.__file__).resolve().parent
        contents: Dict[str, bytes] = {}
        for name in self.ENGINE_FILES:
            source = package / name
            if not source.is_file():
                self.logger.error("The engine file %s does not exist.", source)
                raise FileNotFoundError(f"The engine file {source} does not exist.")
            contents[name] = source.read_bytes()
        self.logger.debug("Read %d engine files.", len(contents))
        return contents

    ############################
    # Publicly Exposed Methods #
    ############################

    def layout(self, tool: str) -> ToolLayout:
        """Read where a tool expects the parts of a plugin.

        Args:
            tool (str): Name of the AI coding tool.

        Returns:
            ToolLayout: The entry of the tool.

        Raises:
            FileNotFoundError: When the layouts file does not exist.
            ValueError: When the file is not a JSON object or does not list the tool.
            pydantic.ValidationError: When the entry lacks a key or has an unknown one.
            SEInvalidToolLayoutException: When a value of the entry is invalid.
        """
        if tool not in self.tools(self.tools_file):
            self.logger.error("The tool %s is not listed in %s.", tool, self.tools_file)
            raise ValueError(f"The tool {tool} is not listed in {self.tools_file}.")
        entries: Dict[str, JsonValue] = json.loads(self.tools_file.read_text(encoding="utf-8"))
        self.logger.debug("Read the layout of %s.", tool)
        return ToolLayout.model_validate(entries[tool])

    def wheel(self) -> str:
        """Name the wheel of the version.

        Returns:
            str: The file name of the wheel.

        Raises:
            ValueError: When the version is blank.
        """
        if not self.version:
            self.logger.error("The version of the engine is blank.")
            raise ValueError("The version of the engine is blank.")
        self.logger.debug("Named the wheel of version %s.", self.version)
        return self.WHEEL.format(version=self.version)

    def url(self) -> str:
        """Give the address the wheel is downloaded from.

        Returns:
            str: The address of the wheel in the release of the version.

        Raises:
            ValueError: When the version is blank.
        """
        address = f"{self.RELEASE_URL.format(version=self.version)}/{self.wheel()}"
        self.logger.debug("The wheel is at %s.", address)
        return address

    def checksum(self) -> str:
        """Read the SHA-256 of the wheel from the checksum file of the release.

        Returns:
            str: The checksum, in lowercase.

        Raises:
            FileNotFoundError: When the checksum file does not exist.
            ValueError: When the version is blank, no line names the wheel or its value is not a SHA-256.
        """
        wheel = self.wheel()
        if not self.checksums_file.is_file():
            self.logger.error("The checksum file %s does not exist.", self.checksums_file)
            raise FileNotFoundError(f"The checksum file {self.checksums_file} does not exist.")
        for line in self.checksums_file.read_text(encoding="utf-8").splitlines():
            digest, _, rest = line.partition(" ")
            if rest[:1] not in (" ", "*") or rest[1:] != wheel:
                continue
            if not self.SHA256_PATTERN.fullmatch(digest):
                self.logger.error("The checksum of %s is not a SHA-256.", wheel)
                raise ValueError(f"The checksum of {wheel} is not a SHA-256.")
            self.logger.debug("Read the checksum of %s.", wheel)
            return digest.lower()
        self.logger.error("The checksum file %s does not name %s.", self.checksums_file, wheel)
        raise ValueError(f"The checksum file {self.checksums_file} does not name {wheel}.")

    def skills(self) -> List[PluginSkill]:
        """Fill the install and setup skills from their templates.

        Returns:
            List[PluginSkill]: The skills, in name order.

        Raises:
            FileNotFoundError: When a template or the checksum file does not exist.
            ValueError: When the version is blank, the checksum is missing or a template is malformed.
        """
        found = [
            self._filled_skill(self.INSTALL_TEMPLATE, self.INSTALL_SKILL),
            self._filled_skill(self.SETUP_TEMPLATE, self.SETUP_SKILL),
        ]
        self.logger.debug("Filled %d skills.", len(found))
        return found

    def manifest(self) -> PluginManifest:
        """Build the manifest of the plugin.

        Returns:
            PluginManifest: The manifest, at the version of the engine.

        Raises:
            SEInvalidPluginManifestException: When the version is blank.
        """
        return PluginManifest(
            name=self.PROGRAM,
            version=self.version,
            description=self.DESCRIPTION,
            homepage=self.REPOSITORY,
            repository=self.REPOSITORY,
            license=self.LICENCE,
        )

    def agent_manifest(self, onboarding: str) -> AgentPluginManifest:
        """Build the root manifest of the plugin, which names its onboarding skill.

        Args:
            onboarding (str): Path of the onboarding skill in the plugin.

        Returns:
            AgentPluginManifest: The manifest, with the OpenAI extensions.

        Raises:
            SEInvalidPluginManifestException: When the version is blank.
            SEAgentPluginManifestInvalidExtensions: When the onboarding path is blank.
        """
        extensions = {AgentPluginManifest.OPENAI: {AgentPluginManifest.ONBOARDING: onboarding}}
        self.logger.debug("Named the onboarding skill %s.", onboarding)
        return AgentPluginManifest.model_validate({**self.manifest().model_dump(), "extensions": extensions})

    def servers(self) -> McpDocument:
        """Build the MCP file of the plugin.

        Returns:
            McpDocument: The server of the engine alone, with no environment value.
        """
        server = McpServer(command=self.SERVER_COMMAND, args=list(self.SERVER_ARGS))
        self.logger.debug("Declared the server %s.", self.SERVER)
        return McpDocument(mcpServers=[McpServerEntry(name=self.SERVER, server=server)])

    def catalogue(self) -> MarketplaceCatalogue:
        """Build the marketplace catalogue that lists the plugin.

        Returns:
            MarketplaceCatalogue: The catalogue, with one entry.

        Raises:
            SEInvalidCatalogueEntryException: When the version is blank.
        """
        entry = CatalogueEntry(
            name=self.PROGRAM, source=f"./{self.PROGRAM}", description=self.DESCRIPTION, version=self.version
        )
        self.logger.debug("Listed %s in the catalogue.", entry.name)
        return MarketplaceCatalogue(name=self.PROGRAM, owner=MarketplaceOwner(name=self.OWNER), plugins=[entry])

    def write(self, folder: Path) -> Path:
        """Write the bundle, in place of an earlier build.

        Args:
            folder (Path): Folder of the marketplace, created with its parents.

        Returns:
            Path: The folder of the plugin.

        Raises:
            FileNotFoundError: When a file of the bundle or the checksum file does not exist.
            ValueError: When ``layout``, ``skills`` or ``checksum`` refuses its input.
            SEInvalidModelException: When a value of a model is invalid.

        Notes:
            - Every input is read before the earlier build is removed.
            - Only ``.claude-plugin`` and the folder of the plugin are removed.
        """
        layouts = [self.layout(tool) for tool in self.tools(self.tools_file)]
        skills = self.skills()
        sha256 = self.checksum()
        script = self.templates_folder / self.SCRIPT_NAME
        if not script.is_file():
            self.logger.error("The script %s does not exist.", script)
            raise FileNotFoundError(f"The script {script} does not exist.")
        program = script.read_bytes()
        engine = self._engine_files()
        plugin = folder / self.PROGRAM
        documents: Dict[Path, Dict[str, JsonValue]] = {}
        files: Dict[Path, bytes] = {}
        for layout in layouts:
            manifest = self.agent_manifest(layout.onboarding) if layout.onboarding else self.manifest()
            documents[plugin / layout.manifest] = manifest.model_dump(by_alias=True)
            documents[plugin / layout.mcp] = self.servers().model_dump(by_alias=True)
            if layout.catalogue:
                documents[folder / layout.catalogue] = self.catalogue().model_dump(by_alias=True)
            for skill in skills:
                files[plugin / layout.skills / skill.name / "SKILL.md"] = skill.text.encode("utf-8")
        scripts = plugin / "skills" / self.INSTALL_SKILL / "scripts"
        files[scripts / self.SCRIPT_NAME] = program
        for name, content in engine.items():
            files[scripts / self.ENGINE_FOLDER / name] = content
        documents[scripts / self.SETTINGS_NAME] = {
            "distribution": self.DISTRIBUTION,
            "sha256": sha256,
            "url": self.url(),
            "version": self.version,
            "wheel": self.wheel(),
        }
        for path, document in documents.items():
            files[path] = (json.dumps(document, indent=2, sort_keys=True) + "\n").encode("utf-8")
        for earlier in (folder / ".claude-plugin", plugin):
            if earlier.exists():
                shutil.rmtree(earlier)
        for path, content in files.items():
            self._write_bytes(path, content)
        self.logger.info("Wrote the plugin %s.", plugin)
        return plugin

    @staticmethod
    def tools(path: Optional[Path] = None) -> List[str]:
        """List the tools a plugin is built for.

        Args:
            path (Optional[Path]): Path of the layouts file, the one beside this file when ``None``.

        Returns:
            List[str]: The sorted names of the tools.

        Raises:
            FileNotFoundError: When the file does not exist.
            ValueError: When the file is not a JSON object.
        """
        logger = getLogger(__name__)
        source = path if path is not None else Path(__file__).resolve().parent / MarketplacePlugin.TOOLS_NAME
        if not source.is_file():
            logger.error("The tools file %s does not exist.", source)
            raise FileNotFoundError(f"The tools file {source} does not exist.")
        try:
            entries: JsonValue = json.loads(source.read_text(encoding="utf-8"))
        except ValueError as error:
            logger.error("The tools file %s is not JSON.", source)
            raise ValueError(f"The tools file {source} is not JSON.") from error
        if not isinstance(entries, dict):
            logger.error("The tools file %s is not a JSON object.", source)
            raise ValueError(f"The tools file {source} is not a JSON object.")
        logger.debug("Read %d tools.", len(entries))
        return sorted(entries)

    @staticmethod
    def version_of(pyproject: Path) -> str:
        """Read the version of a project file.

        Args:
            pyproject (Path): Path of the ``pyproject.toml``.

        Returns:
            str: The version, stripped.

        Raises:
            FileNotFoundError: When the file does not exist.
            ValueError: When the file is not TOML or has no non-blank version.
        """
        logger = getLogger(__name__)
        if not pyproject.is_file():
            logger.error("The project file %s does not exist.", pyproject)
            raise FileNotFoundError(f"The project file {pyproject} does not exist.")
        try:
            content = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        except ValueError as error:
            logger.error("The project file %s is not TOML.", pyproject)
            raise ValueError(f"The project file {pyproject} is not TOML.") from error
        project = content.get("project")
        version = project.get("version") if isinstance(project, dict) else None
        if not isinstance(version, str) or not version.strip():
            logger.error("The project file %s has no version.", pyproject)
            raise ValueError(f"The project file {pyproject} has no version.")
        logger.debug("Read the version %s.", version.strip())
        return version.strip()

    @staticmethod
    def main() -> int:
        """Write the bundle, as the environment names the inputs.

        Returns:
            int: 0 when the bundle is written, 1 when an input is missing or invalid.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        logger = getLogger(__name__)
        pyproject = Path(os.environ.get("HSCAFFOLD_PYPROJECT") or MarketplacePlugin.PYPROJECT)
        checksums = Path(os.environ.get("HSCAFFOLD_CHECKSUMS") or MarketplacePlugin.CHECKSUMS)
        folder = Path(os.environ.get("HSCAFFOLD_MARKETPLACE_FOLDER") or MarketplacePlugin.PLUGIN_FOLDER)
        try:
            version = MarketplacePlugin.version_of(pyproject)
            sys.stdout.write(f"{MarketplacePlugin(version, checksums).write(folder)}\n")
        except FileNotFoundError:
            sys.stdout.write("The project file, the checksums or a file of the bundle is missing.\n")
            return 1
        except (ValueError, ValidationError, SEInvalidModelException):
            sys.stdout.write("The project file, the checksums, a template or a tool layout is not valid.\n")
            return 1
        logger.info("Wrote the bundle in %s.", folder)
        return 0


if __name__ == "__main__":
    sys.exit(MarketplacePlugin.main())
