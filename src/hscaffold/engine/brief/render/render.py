from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.brief.untrusted.untrusted import UntrustedBlock
from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.model.engine.brief.untrusted.untrusted import UntrustedBriefs


class BriefRenderer(TemplateRenderer):
    """Fill a brief template, neutralising the values of its untrusted fields first.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that lists the untrusted fields of each template.
        app (AppConfigFile): The reader of ``app.yaml``, which also places the templates.
        block (UntrustedBlock): What neutralises the delimiters of an untrusted block.
        logger (Logger): The logger of the renderer.

    Notes:
        - **No value is ever logged**, only template names and counts.
    """

    SECTION: ClassVar[str] = "untrusted-briefs"

    def __init__(
        self,
        app: Optional[AppConfigFile] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            app (Optional[AppConfigFile]): The reader of ``app.yaml``, the shipped file by default.
            text_file (Optional[TextFile]): The reader and writer of text files, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__((), text_file)
        self.logger = logger if logger else getLogger(__name__)
        self.app = app if app else AppConfigFile()
        self.block = UntrustedBlock()

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalog(self) -> UntrustedBriefs:
        """Read the catalogue of the untrusted fields.

        Returns:
            UntrustedBriefs: The validated section.

        Raises:
            SEAppConfigUnreadable: If ``app.yaml`` is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If the section is absent.
            SEInvalidUntrustedBriefsException: If the section is invalid.
        """
        catalog = UntrustedBriefs.model_validate(self.app.section(self.SECTION))
        self.logger.debug("The catalogue lists %d templates.", len(catalog.templates))
        return catalog

    def name_of(self, path: Path) -> str:
        """Name a template by its path below the templates folder.

        Args:
            path (Path): The file of the template.

        Returns:
            str: The relative POSIX path, or ``""`` when the file is outside the folder.

        Notes:
            - Both paths are made absolute and lexically normalised first, so that a relative path or a ``..`` does not
              hide a catalogued template. Symbolic links are not followed.
        """
        folder = Path(os.path.abspath(self.app.templates()))
        try:
            name = Path(os.path.abspath(path)).relative_to(folder).as_posix()
        except ValueError:
            self.logger.debug("The template %s is outside the templates folder.", path.name)
            return ""
        self.logger.debug("Named the template %s.", name)
        return name

    def fields(self, path: Path) -> List[str]:
        """Give the untrusted fields of a template.

        Args:
            path (Path): The file of the template.

        Returns:
            List[str]: The catalogued placeholder names, empty when the template is not listed or is outside the
                templates folder.

        Raises:
            SEAppConfigUnreadable: If ``app.yaml`` is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If the section is absent.
            SEInvalidUntrustedBriefsException: If the section is invalid.
        """
        name = self.name_of(path)
        if not name:
            return []
        fields = self.catalog().templates.get(name, [])
        self.logger.debug("The template %s has %d untrusted fields.", name, len(fields))
        return fields

    def fill(self, path: Path, values: Dict[str, str]) -> str:
        """Fill a template, after neutralising the values of its untrusted fields.

        Args:
            path (Path): The file of the template.
            values (Dict[str, str]): The value of each placeholder, by name.

        Returns:
            str: The filled text.

        Raises:
            SETemplateVariableMissing: When a placeholder has no value.
            SEAppConfigUnreadable: If ``app.yaml`` is missing, cannot be read or is not YAML.
            SEAppConfigSectionMissing: If the section is absent.
            SEInvalidUntrustedBriefsException: If the section is invalid.
        """
        untrusted = [name for name in self.fields(path) if name in values]
        safe = {**values, **{name: self.block.neutralise(values[name]) for name in untrusted}}
        filled = super().fill(path, safe)
        self.logger.info("Filled the brief %s with %d untrusted values.", path.name, len(untrusted))
        return filled
