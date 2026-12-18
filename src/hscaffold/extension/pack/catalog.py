from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile


class PackRuleCatalog:
    """The rules of one language pack, read from ``app.yaml`` or a YAML catalogue, and the convention suite.

    Attributes:
        CATALOG_FILE (ClassVar[str]): The catalogue of rules of a pack that is not shipped, in the pack's folder.
        TEMPLATES_FOLDER (ClassVar[str]): The folder of the templates of a pack that is not shipped, in its folder.
        TEMPLATES_ROOT (ClassVar[str]): The folder of the convention templates, in the pack's templates folder.
        TARGET_ROOT (ClassVar[str]): The folder of the convention suite in a generated project.
        TEMPLATE_SUFFIX (ClassVar[str]): The suffix of every template, dropped from its target.
        RENAMED_SUFFIXES (ClassVar[Tuple[str, ...]]): The file name endings whose dashes are written as underscores.
        folder (Path): The folder of the pack.
        logger (Logger): Logger instance.

    Notes:
        - A shipped pack reads ``pack.<pack>.rules`` of ``app.yaml`` and ``conf/templates/pack/<pack>``.
        - Each entry of the catalogue has a ``name``, a ``statement`` and its ``enforcers``, whatever the language.
        - A pack with no convention templates, as TypeScript's, has no suite: its rules name commands.
    """

    CATALOG_FILE: ClassVar[str] = "rule/rules.yaml"
    TEMPLATES_FOLDER: ClassVar[str] = "templates"
    TEMPLATES_ROOT: ClassVar[str] = "convention"
    TARGET_ROOT: ClassVar[str] = "tests/convention"
    TEMPLATE_SUFFIX: ClassVar[str] = ".tpl"
    RENAMED_SUFFIXES: ClassVar[Tuple[str, ...]] = (".py", ".py.txt")

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the catalogue of one pack.

        Args:
            folder (Path): The folder of the pack.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_name(self, name: str) -> str:
        """Give the file name of a target from its template's name.

        Args:
            name (str): The file name of the template.

        Returns:
            str: The name without ``.tpl``, with its dashes written as underscores for a Python file.
        """
        target = name[: -len(self.TEMPLATE_SUFFIX)] if name.endswith(self.TEMPLATE_SUFFIX) else name
        if target.endswith(self.RENAMED_SUFFIXES):
            target = target.replace("-", "_")
        self.logger.debug("Named the target %s after the template %s.", target, name)
        return target

    ############################
    # Publicly Exposed Methods #
    ############################

    def rules(self) -> List[PackRule]:
        """List the rules of the catalogue, in file order.

        Returns:
            List[PackRule]: One rule per entry.

        Raises:
            SEPackRuleInvalidName: When an entry has a bad name.
            SEPackRuleInvalidStatement: When an entry has a bad statement.
            SEPackRuleInvalidEnforcers: When an entry has bad enforcers.
        """
        app = AppConfigFile()
        owner = app.owner_of(self.folder / self.TEMPLATES_FOLDER)
        if owner:
            data = app.section(*owner, "rules")
        else:
            data = yaml.safe_load((self.folder / self.CATALOG_FILE).read_text(encoding="utf-8"))
        listed = data["rules"] if isinstance(data, dict) else []
        entries = listed if isinstance(listed, list) else []
        rules = [PackRule.model_validate(entry) for entry in entries]
        self.logger.debug("Read %d rules from %s.", len(rules), self.CATALOG_FILE)
        return rules

    def files(self, prefix: str) -> List[SkeletonFile]:
        """List the files of the convention suite of one folder, without writing any.

        Args:
            prefix (str): ``""`` for the root folder, or the folder followed by a slash.

        Returns:
            List[SkeletonFile]: One file per template below the convention folder, sorted by template path, or none when
                the pack has no convention folder.
        """
        root = AppConfigFile().templates_of(self.folder / self.TEMPLATES_FOLDER) / self.TEMPLATES_ROOT
        relatives = sorted(path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file())
        names: Dict[str, str] = {}
        for relative in relatives:
            folder, _, name = relative.rpartition("/")
            target = (folder + "/" if folder else "") + self._target_name(name)
            names[relative] = prefix + self.TARGET_ROOT + "/" + target
        files = [
            SkeletonFile(target_path=target, template=self.TEMPLATES_ROOT + "/" + relative)
            for relative, target in names.items()
        ]
        self.logger.debug("Listed %d convention files for the prefix %r.", len(files), prefix)
        return files
