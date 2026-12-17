from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Sequence

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.exception import SETemplateNotFound, SETemplateVariableInvalid, SETemplateVariableMissing
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.engine.managed.rendered.file.file import RenderedFile


class TemplateRenderer:
    """Fill the placeholders of a template, from the validated ``harness.yaml`` or from given values.

    Attributes:
        VARIABLE_PATTERN (ClassVar[Pattern[str]]): A placeholder, a dotted path between double braces.
        NAME_PATTERN (ClassVar[Pattern[str]]): A placeholder that is one kebab-case name, with no dot.
        TRUE_TEXT (ClassVar[str]): The text of a true value.
        FALSE_TEXT (ClassVar[str]): The text of a false value.
        templates (Sequence[Template]): The templates that can be rendered.
        text_file (TextFile): The reader and writer of text files.
        logger (Logger): The logger of the renderer.

    Notes:
        - **No variable value is ever logged**, only its name.
        - ``render`` fills a template of ``templates`` from ``harness.yaml``, ``fill`` fills any file from a mapping.
    """

    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"\{\{\s*([a-z0-9][a-z0-9-]*(?:\.[a-z0-9][a-z0-9-]*)*)\s*\}\}"
    )
    NAME_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{\{\s*([a-z0-9]+(?:-[a-z0-9]+)*)\s*\}\}")
    TRUE_TEXT: ClassVar[str] = "true"
    FALSE_TEXT: ClassVar[str] = "false"

    def __init__(
        self,
        templates: Sequence[Template] = (),
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            templates (Sequence[Template]): The templates ``render`` finds by id, none by default.
            text_file (Optional[TextFile]): The reader and writer of text files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.templates = templates
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _find(self, template_id: str) -> Template:
        """Find a template by its id.

        Args:
            template_id (str): The id of the template.

        Returns:
            Template: The first template with this id.

        Raises:
            SETemplateNotFound: If no template has this id.
        """
        self.logger.debug("Looking up template %s.", template_id)
        for template in self.templates:
            if template.id == template_id:
                return template
        self.logger.error("Template %s is not found.", template_id)
        raise SETemplateNotFound(
            f"Template {template_id} is not found.",
            "Use the id of a template the engine ships.",
        )

    def _lookup(self, data: JsonValue, variable: str, template_id: str) -> JsonValue:
        """Follow a dotted path in the configuration data.

        Args:
            data (JsonValue): The configuration as JSON data.
            variable (str): The dotted path of the variable.
            template_id (str): The id of the template, for the messages.

        Returns:
            JsonValue: The value at the path.

        Raises:
            SETemplateVariableMissing: If a key, an index or the value is absent.
        """
        current: JsonValue = data
        for segment in variable.split("."):
            if isinstance(current, dict) and segment in current:
                current = current[segment]
            elif isinstance(current, list) and segment.isdecimal() and int(segment) < len(current):
                current = current[int(segment)]
            else:
                current = None
                break
        if current is None:
            self.logger.error("Variable %s is missing for template %s.", variable, template_id)
            raise SETemplateVariableMissing(
                f"Variable {variable} of template {template_id} has no value in harness.yaml.",
                f"Set {variable} in harness.yaml.",
            )
        return current

    def _text_of(self, value: JsonValue, variable: str, template_id: str) -> str:
        """Turn a value into the text that replaces its placeholder.

        Args:
            value (JsonValue): The value of the variable.
            variable (str): The dotted path of the variable.
            template_id (str): The id of the template, for the messages.

        Returns:
            str: The text of the value.

        Raises:
            SETemplateVariableInvalid: If the value is a mapping or a list.
        """
        if isinstance(value, bool):
            return self.TRUE_TEXT if value else self.FALSE_TEXT
        if isinstance(value, (dict, list)):
            self.logger.error("Variable %s is not a scalar in template %s.", variable, template_id)
            raise SETemplateVariableInvalid(
                f"Variable {variable} of template {template_id} is not a single value.",
                f"Use a placeholder that names a text, a number or a boolean instead of {variable}.",
            )
        return value if isinstance(value, str) else str(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def fill(self, path: Path, values: Dict[str, str]) -> str:
        """Read a file and replace each placeholder by its value, in one pass.

        Args:
            path (Path): The file to read.
            values (Dict[str, str]): The value of each placeholder, by name.

        Returns:
            str: The filled text. A value that holds a placeholder is not expanded again.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
        """
        text = self.text_file.read(path)
        missing = [name for name in self.NAME_PATTERN.findall(text) if name not in values]
        if missing:
            self.logger.error("The placeholders %s have no value.", ", ".join(dict.fromkeys(missing)))
            raise SETemplateVariableMissing(
                f"The placeholder {missing[0]} has no value in {path.name}.",
                "Give a value to every placeholder of the file.",
            )
        self.logger.debug("Filled %s.", path)
        return self.NAME_PATTERN.sub(lambda match: values[match.group(1)], text)

    def render(self, template_id: str, config: HarnessConfig) -> RenderedFile:
        """Render a template with the values of the configuration.

        Args:
            template_id (str): The id of the template.
            config (HarnessConfig): The validated ``harness.yaml``.

        Returns:
            RenderedFile: The text, with the template's id and version.

        Raises:
            SETemplateNotFound: If no template has this id.
            SETemplateVariableMissing: If a placeholder has no value.
            SETemplateVariableInvalid: If a placeholder names a mapping or a list.
        """
        template = self._find(template_id)
        source = self.text_file.read(template.path)
        data: Dict[str, JsonValue] = config.model_dump(mode="json")
        pieces: List[str] = []
        position = 0
        for match in self.VARIABLE_PATTERN.finditer(source):
            variable = match.group(1)
            self.logger.debug("Filling variable %s.", variable)
            value = self._lookup(data, variable, template_id)
            pieces.append(source[position : match.start()])
            pieces.append(self._text_of(value, variable, template_id))
            position = match.end()
        pieces.append(source[position:])
        rendered = RenderedFile(
            text=self.text_file.normalise("".join(pieces)),
            template_id=template.id,
            template_version=template.version,
        )
        self.logger.info("Rendered template %s version %s.", template.id, template.version)
        return rendered

    def write(self, template_id: str, config: HarnessConfig, path: Path) -> RenderedFile:
        """Render a template and write the result.

        Args:
            template_id (str): The id of the template.
            config (HarnessConfig): The validated ``harness.yaml``.
            path (Path): The file to write.

        Returns:
            RenderedFile: The text that was written.

        Notes:
            - When the rendering fails, nothing is created.
        """
        rendered = self.render(template_id, config)
        self.text_file.write(path, rendered.text)
        self.logger.info("Wrote template %s to %s.", template_id, path)
        return rendered
