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
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.core.packaging.marketplace.catalogue.catalogue import MarketplaceCatalogue
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry
from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest
from hscaffold.model.core.packaging.marketplace.skill.skill import PluginSkill


class MarketplacePlugin:
    """Plugin of one AI coding tool, built from the command skills of the engine.

    Attributes:
        PROGRAM (str): Name of the program, of the plugin and of its folder.
        DISTRIBUTION (str): Name of the Python distribution the install skill installs.
        REPOSITORY (str): Address of the source repository.
        LICENCE (str): Licence of the plugin.
        OWNER (str): Owner of the marketplace catalogue.
        DESCRIPTION (str): What the plugin does.
        TOOLS_NAME (str): File name of the layouts of the tools, beside this file.
        TEMPLATE_NAME (str): File name of the install skill template, beside this file.
        INSTALL_SKILL (str): Name of the install skill.
        SKILLS_FOLDER (str): Default folder of the command skill templates, relative to the working folder.
        PLUGIN_FOLDER (str): Default folder of the plugins, relative to the working folder.
        PYPROJECT (str): Default project file, relative to the working folder.
        PROJECT_NAME (str): Text that replaces the project name of a skill.
        PLACEHOLDER (re.Pattern[str]): Pattern of the project name placeholder.
        FRONT_MATTER (re.Pattern[str]): Pattern of a leading front matter block holding a name and a description.
        tool (str): Name of the AI coding tool.
        version (str): Version of the engine, stripped.
        skills_folder (Path): Folder of the command skill templates.
        tools_file (Path): Path of the layouts of the tools.
        template (Path): Path of the install skill template.
        logger (Logger): Logger of the plugin.

    Notes:
        - This file runs with the project (``uv run --locked --no-dev python packaging/marketplaces/plugin.py``), and
          is never imported as a package.
        - Running it again on the same inputs writes the same bytes.
    """

    PROGRAM: ClassVar[str] = "hscaffold"
    DISTRIBUTION: ClassVar[str] = "harness-scaffold"
    REPOSITORY: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold"
    LICENCE: ClassVar[str] = "Apache-2.0"
    OWNER: ClassVar[str] = "gpbcom"
    DESCRIPTION: ClassVar[str] = "Installs the Harness-Scaffold engine and its skills."
    TOOLS_NAME: ClassVar[str] = "tools.json"
    TEMPLATE_NAME: ClassVar[str] = "install.md.template"
    INSTALL_SKILL: ClassVar[str] = "hscaffold-install"
    SKILLS_FOLDER: ClassVar[str] = "src/hscaffold/conf/templates/adapter/ai/command"
    PLUGIN_FOLDER: ClassVar[str] = "build/marketplaces"
    PYPROJECT: ClassVar[str] = "pyproject.toml"
    PROJECT_NAME: ClassVar[str] = "the current project"
    PLACEHOLDER: ClassVar[re.Pattern[str]] = re.compile(r"\{\{\s*project\.name\s*\}\}")
    FRONT_MATTER: ClassVar[re.Pattern[str]] = re.compile(
        r"\A---\n"
        r"(?=(?:(?!---$).*\n)*?name:[ \t]*(?P<name>\S.*?)[ \t]*$)"
        r"(?=(?:(?!---$).*\n)*?description:[ \t]*\S)"
        r"(?:(?!---$).*\n)*?---$",
        re.MULTILINE,
    )

    def __init__(
        self,
        tool: str,
        version: str,
        skills: Path,
        tools: Optional[Path] = None,
        template: Optional[Path] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the plugin of one tool.

        Args:
            tool (str): Name of the AI coding tool.
            version (str): Version of the engine.
            skills (Path): Folder of the command skill templates.
            tools (Optional[Path]): Path of the layouts of the tools, the one beside this file when ``None``.
            template (Optional[Path]): Path of the install skill template, the one beside this file when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.tool = tool
        self.version = version.strip()
        self.skills_folder = skills
        self.tools_file = tools if tools is not None else Path(__file__).resolve().parent / self.TOOLS_NAME
        self.template = template if template is not None else Path(__file__).resolve().parent / self.TEMPLATE_NAME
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

    def _install_skill(self) -> PluginSkill:
        """Fill the install skill from its template.

        Returns:
            PluginSkill: The install skill.

        Raises:
            FileNotFoundError: When the template does not exist.
            ValueError: When the template holds an unknown or malformed placeholder, or is not a skill.
        """
        if not self.template.is_file():
            self.logger.error("The template %s does not exist.", self.template)
            raise FileNotFoundError(f"The template {self.template} does not exist.")
        template = Template(self.template.read_text(encoding="utf-8"))
        try:
            text = template.substitute(version=self.version, distribution=self.DISTRIBUTION)
        except KeyError as error:
            self.logger.error("The template %s holds an unknown placeholder.", self.template)
            raise ValueError(f"The template {self.template} holds an unknown placeholder.") from error
        self.logger.debug("Filled the template %s.", self.template)
        return self._checked(self.template, text, self.INSTALL_SKILL)

    def _write_text(self, path: Path, text: str) -> None:
        """Write one file of the plugin.

        Args:
            path (Path): Path of the file, its parents created.
            text (str): Content of the file.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as output:
            output.write(text)
        self.logger.debug("Wrote %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def layout(self) -> ToolLayout:
        """Read where the tool expects the parts of a plugin.

        Returns:
            ToolLayout: The entry of the tool.

        Raises:
            FileNotFoundError: When the layouts file does not exist.
            ValueError: When the file is not a JSON object or does not list the tool.
            pydantic.ValidationError: When the entry lacks a key or has an unknown one.
            SEInvalidToolLayoutException: When a value of the entry is invalid.
        """
        if self.tool not in self.tools(self.tools_file):
            self.logger.error("The tool %s is not listed in %s.", self.tool, self.tools_file)
            raise ValueError(f"The tool {self.tool} is not listed in {self.tools_file}.")
        entries: Dict[str, JsonValue] = json.loads(self.tools_file.read_text(encoding="utf-8"))
        self.logger.debug("Read the layout of %s.", self.tool)
        return ToolLayout.model_validate(entries[self.tool])

    def skills(self) -> List[PluginSkill]:
        """Read the command skills and fill the install skill.

        Returns:
            List[PluginSkill]: The skills, in name order.

        Raises:
            FileNotFoundError: When the skills folder or the template does not exist.
            ValueError: When the version is blank, there is no skill or a skill is malformed.
            SEInvalidPluginSkillException: When a skill name is not kebab-case.
        """
        if not self.version:
            self.logger.error("The version of the engine is blank.")
            raise ValueError("The version of the engine is blank.")
        if not self.skills_folder.is_dir():
            self.logger.error("The skills folder %s does not exist.", self.skills_folder)
            raise FileNotFoundError(f"The skills folder {self.skills_folder} does not exist.")
        sources = sorted(self.skills_folder.glob("*.md"))
        if not sources:
            self.logger.error("The skills folder %s holds no skill.", self.skills_folder)
            raise ValueError(f"The skills folder {self.skills_folder} holds no skill.")
        found: List[PluginSkill] = [self._install_skill()]
        for source in sources:
            text = self.PLACEHOLDER.sub(self.PROJECT_NAME, source.read_text(encoding="utf-8"))
            found.append(self._checked(source, text, source.stem))
        self.logger.debug("Read %d skills.", len(found))
        return sorted(found, key=lambda skill: skill.name)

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
        return MarketplaceCatalogue(name=self.PROGRAM, owner={"name": self.OWNER}, plugins=[entry])

    def write(self, folder: Path) -> Path:
        """Write the plugin of the tool, in place of an earlier build.

        Args:
            folder (Path): Folder of the plugins, created with its parents.

        Returns:
            Path: The folder of the plugin.

        Raises:
            FileNotFoundError: When ``layout`` or ``skills`` cannot find a file.
            ValueError: When ``layout`` or ``skills`` refuses its input.
            SEInvalidModelException: When ``layout`` or ``skills`` refuses a value.

        Notes:
            - Every input is read before the earlier build is removed.
        """
        layout = self.layout()
        skills = self.skills()
        root = folder / self.tool
        plugin = root / self.PROGRAM
        documents = {plugin / layout.manifest: self.manifest().model_dump()}
        if layout.catalogue:
            documents[root / layout.catalogue] = self.catalogue().model_dump()
        if root.exists():
            shutil.rmtree(root)
        for path, document in documents.items():
            self._write_text(path, json.dumps(document, indent=2, sort_keys=True) + "\n")
        for skill in skills:
            self._write_text(plugin / layout.skills / skill.name / "SKILL.md", skill.text)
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
        """Write the plugin of every tool, as the environment names the inputs.

        Returns:
            int: 0 when every plugin is written, 1 when an input is missing or invalid.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        logger = getLogger(__name__)
        pyproject = Path(os.environ.get("HSCAFFOLD_PYPROJECT") or MarketplacePlugin.PYPROJECT)
        skills = Path(os.environ.get("HSCAFFOLD_SKILLS_FOLDER") or MarketplacePlugin.SKILLS_FOLDER)
        folder = Path(os.environ.get("HSCAFFOLD_MARKETPLACE_FOLDER") or MarketplacePlugin.PLUGIN_FOLDER)
        try:
            version = MarketplacePlugin.version_of(pyproject)
            for tool in MarketplacePlugin.tools():
                sys.stdout.write(f"{MarketplacePlugin(tool, version, skills).write(folder)}\n")
        except FileNotFoundError:
            sys.stdout.write("The project file, the skills or a file of the plugins is missing.\n")
            return 1
        except (ValueError, ValidationError, SEInvalidModelException):
            sys.stdout.write("The project file, a skill or a tool layout is not valid.\n")
            return 1
        logger.info("Wrote the plugins in %s.", folder)
        return 0


if __name__ == "__main__":
    sys.exit(MarketplacePlugin.main())
