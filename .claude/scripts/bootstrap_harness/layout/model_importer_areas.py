from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Optional, Set

# Third-party imports
import yaml

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout


class ModelImporterAreas:
    """The areas a change to a module of ``erp_models`` reaches: those of the packages that import it (D576, TKT-16).

    Attributes:
        IMPORTERS (str): The committed map of each module of ``erp_models`` to the packages that import it.
        MODELS_SOURCE (str): The folder its keys are relative to.
        logger (Logger): Logger instance.

    Notes:
        - The map is ``backend/models/importers.yaml``, written by ``python3 .github/scripts/models/importers.py
          write`` and checked by ``tests/ci/models/test_model_importers.py``: its keys are module paths under
          ``src/erp_models/``, its values workspace distribution names, mapped here to their folders.
        - **A module the map does not list yet (a new one) reaches no area**: the ticket's own areas, from the ticket
          graph, cover it. A map that is missing or cannot be read reaches none either, so the start rule stays as it
          was before the map existed.
    """

    IMPORTERS: ClassVar[str] = "backend/models/importers.yaml"
    MODELS_SOURCE: ClassVar[str] = "backend/models/src/erp_models/"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading of the map.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def importers(self, root: Path) -> Dict[str, List[str]]:
        """Return the packages that import each module of ``erp_models``, as the committed map says.

        Args:
            root (Path): The tree that holds the map.

        Returns:
            Dict[str, List[str]]: The distribution names, by module path under ``src/erp_models/``; empty without a
            readable map.
        """
        path = root / self.IMPORTERS
        if not path.is_file():
            return {}
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            self.logger.warning("%s cannot be read (%s): no model area is known.", self.IMPORTERS, type(error).__name__)
            return {}
        modules = data.get("modules") if isinstance(data, dict) else None
        if not isinstance(modules, dict):
            return {}
        return {str(key): [str(name) for name in value] for key, value in modules.items() if isinstance(value, list)}

    def areas_of(self, files: Iterable[str], root: Path) -> Set[str]:
        """Return the package folders whose code imports a module of ``erp_models`` among the given files.

        Args:
            files (Iterable[str]): Files or folders a ticket changes, relative to the root.
            root (Path): The tree that holds the map and the packages.

        Returns:
            Set[str]: The folders of the importing packages: ``backend/<service>``, ``backend/services/<service>`` or
            ``backend/shared/<lib>``.

        Notes:
            A folder under ``src/erp_models/`` reaches the importers of every module under it. An importer whose
            folder the tree does not hold is left out.
        """
        wanted = [name.strip().removeprefix("./") for name in files]
        wanted = [name for name in wanted if name.startswith(self.MODELS_SOURCE)]
        if not wanted:
            return set()
        importers = self.importers(root)
        folders = BackendLayout(root).distributions() if importers else {}
        found: Set[str] = set()
        for name in wanted:
            key = name[len(self.MODELS_SOURCE) :].rstrip("/")
            for module, packages in importers.items():
                if module == key or module.startswith(f"{key}/") or not key:
                    found |= {folders[package] for package in packages if package in folders}
        self.logger.debug("%d model files reach %d areas.", len(wanted), len(found))
        return found
