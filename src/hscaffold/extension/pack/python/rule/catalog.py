from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.model.extension.pack.rule.rule import PackRule
from hscaffold.model.extension.pack.skeleton.file.file import SkeletonFile


class PythonRuleCatalog:
    """The rules of the Python pack, read from its YAML catalogue, and the convention suite that enforces them.

    Attributes:
        CATALOG_FILE (ClassVar[str]): The catalogue of rules, beside this file.
        TEMPLATES_ROOT (ClassVar[str]): The folder of the convention templates, in the pack's templates folder.
        TARGET_ROOT (ClassVar[str]): The folder of the convention suite in a generated project.
        TEMPLATE_SUFFIX (ClassVar[str]): The suffix of every template, dropped from its target.
        RENAMED_SUFFIXES (ClassVar[Tuple[str, ...]]): The file name endings whose dashes are written as underscores.
        logger (Logger): Logger instance.
    """

    CATALOG_FILE: ClassVar[str] = "rules.yaml"
    TEMPLATES_ROOT: ClassVar[str] = "convention"
    TARGET_ROOT: ClassVar[str] = "tests/convention"
    TEMPLATE_SUFFIX: ClassVar[str] = ".tpl"
    RENAMED_SUFFIXES: ClassVar[Tuple[str, ...]] = (".py", ".py.txt")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the catalogue.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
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
            List[PackRule]: One rule per entry, enforced by the scanner of its family.

        Raises:
            SEPackRuleInvalidName: When an entry has a bad name.
            SEPackRuleInvalidStatement: When an entry has a bad statement.
        """
        path = Path(__file__).resolve().parent / self.CATALOG_FILE
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        rules: List[PackRule] = []
        for entry in data["rules"]:
            scanner = "/".join((self.TARGET_ROOT, "scanner", entry["family"], entry["name"].replace("-", "_") + ".py"))
            rules.append(PackRule(name=entry["name"], statement=entry["statement"], enforcers=[scanner]))
        self.logger.debug("Read %d rules from %s.", len(rules), self.CATALOG_FILE)
        return rules

    def files(self, prefix: str) -> List[SkeletonFile]:
        """List the files of the convention suite of one folder, without writing any.

        Args:
            prefix (str): ``""`` for the root folder, or the folder followed by a slash.

        Returns:
            List[SkeletonFile]: One file per template below the convention folder, sorted by template path.
        """
        templates = Path(__file__).resolve().parent.parent / "templates"
        root = templates / self.TEMPLATES_ROOT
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
