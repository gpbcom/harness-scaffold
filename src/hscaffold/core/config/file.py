from __future__ import annotations

# Standard library imports
import os
from copy import deepcopy
from logging import Logger, getLogger
from pathlib import Path
from tempfile import mkstemp
from typing import Dict, List, Mapping, Optional, Type

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError, create_model

# First-party imports
from hscaffold.core.config.company.company import CompanyLevelFile
from hscaffold.core.config.company.exception import SECompanyLevelCredentialError, SECompanyLevelLockedKeyError
from hscaffold.core.config.exception import (
    SEHarnessFileKeyInvalid,
    SEHarnessFileMissing,
    SEHarnessFileUnparsable,
    SEHarnessFileUnreadable,
    SEHarnessFileUnwritable,
)
from hscaffold.core.config.people.people import People
from hscaffold.core.exception import SEException
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.orchestrator.exception import SEOrchestratorConfigInvalidRouting
from hscaffold.model.core.config.team.exception import SEInvalidTeamConfigException


class HarnessConfigFile:
    """The harness.yaml file: read, parsed and validated, or written, by this class only.

    Attributes:
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file, no YAML text and no exception message is ever logged**, only paths and type names.
        - **A credential is refused before anything is written**, and its value is never logged.
        - The text written is the same bytes on every system: UTF-8, LF line ends, keys in the model's order.
        - With ``extends``, a loaded configuration holds the company's keys too. **A caller that writes a whole loaded
          configuration back would copy them into the project**: ``write_keys`` is the way to change one key.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the file's reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> str:
        """Read the text of the file as UTF-8, any line end accepted.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("The file %s does not exist.", path)
            raise SEHarnessFileMissing(
                f"The file {path} does not exist.",
                "Create it, or pass the path of an existing harness.yaml.",
            )
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEHarnessFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error

    def _parse(self, path: Path, text: str) -> JsonValue:
        """Parse YAML text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The YAML text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEHarnessFileUnparsable: If the text is not valid YAML.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}, column {mark.column + 1}" if mark is not None else ""
            raise SEHarnessFileUnparsable(
                f"Cannot parse {path}{where}.",
                "Fix the YAML syntax of the file.",
            ) from error
        return data

    def _find_credential(self, value: JsonValue, prefix: str) -> Optional[str]:
        """Find the first mapping key that names a credential.

        Args:
            value (JsonValue): A mapping, a list or a scalar of the dumped model.
            prefix (str): The dotted path of the value, empty at the root.

        Returns:
            Optional[str]: The dotted path of the first credential key, or ``None``.
        """
        self.logger.debug("Looking for a credential key under %r.", prefix)
        if isinstance(value, dict):
            for key, item in value.items():
                path = f"{prefix}.{key}" if prefix else str(key)
                if HarnessSection.is_credential(str(key)):
                    return path
                found = self._find_credential(item, path)
                if found:
                    return found
        elif isinstance(value, list):
            for index, item in enumerate(value):
                found = self._find_credential(item, f"{prefix}[{index}]")
                if found:
                    return found
        return None

    def _refuse_key(self, key: str, value: JsonValue, action: str, cause: Optional[BaseException] = None) -> None:
        """Log and raise the refusal of one key.

        Args:
            key (str): The dotted key refused.
            value (JsonValue): The value refused, quoted in the cause and never logged.
            action (str): What is expected.
            cause (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SEHarnessFileKeyInvalid: Always.
        """
        self.logger.error("Refused the key %s.", key)
        raise SEHarnessFileKeyInvalid(f"Invalid {key}: {value!r}.", action) from cause

    def _merge(self, data: Dict[str, JsonValue], values: Mapping[str, JsonValue]) -> Dict[str, JsonValue]:
        """Copy the data and set each dotted key in the copy.

        Args:
            data (Dict[str, JsonValue]): The mapping read from the file.
            values (Mapping[str, JsonValue]): The dotted keys and their values.

        Returns:
            Dict[str, JsonValue]: The merged copy, the data itself being left as it was.

        Raises:
            SEHarnessFileKeyInvalid: If the path of a key goes through a value that is not a mapping.
        """
        merged = deepcopy(data)
        for key, value in values.items():
            self.logger.debug("Setting the key %s.", key)
            parts = key.split(".")
            node = merged
            for part in parts[:-1]:
                child = node.setdefault(part, {})
                if isinstance(child, dict):
                    node = child
                else:
                    self._refuse_key(
                        key,
                        value,
                        f"Replace {part!r} by a mapping first, or write a key that does not go through it.",
                    )
            node[parts[-1]] = deepcopy(value)
        return merged

    def _check_leaves(
        self, model: Type[HarnessSection], top: str, data: JsonValue, values: Mapping[str, JsonValue]
    ) -> None:
        """Check the keys given of a section that lacks required keys, one validator at a time.

        Args:
            model (Type[HarnessSection]): The model of the section.
            top (str): The top-level key of the section.
            data (JsonValue): The section as merged.
            values (Mapping[str, JsonValue]): The dotted keys given.

        Raises:
            SEHarnessFileKeyInvalid: If a validator of the model refuses a key given.
        """
        self.logger.debug("Checking the keys given of %s one by one.", top)
        names = {str(field.alias): name for name, field in model.model_fields.items()}
        for key in values:
            parts = key.split(".")
            if parts[0] != top or len(parts) != 2 or not isinstance(data, dict):
                continue
            validator = getattr(model, f"validate_{names.get(parts[1], '')}", None)
            if validator is None:
                continue
            try:
                validator(data[parts[1]])
            except (SEException, ValueError) as error:
                self._refuse_key(key, data[parts[1]], "Use a value the harness.yaml schema accepts.", error)

    def _check_section(self, top: str, data: JsonValue, values: Mapping[str, JsonValue]) -> None:
        """Validate one top-level section against the field of HarnessConfig of that key.

        Args:
            top (str): The top-level key.
            data (JsonValue): The section as merged.
            values (Mapping[str, JsonValue]): The dotted keys given.

        Raises:
            SEHarnessFileKeyInvalid: If the key is no field of HarnessConfig, or the model refuses the value.
        """
        self.logger.debug("Checking the section %s.", top)
        fields = {str(field.alias): (name, field) for name, field in HarnessConfig.model_fields.items()}
        given = [key for key in values if key.split(".")[0] == top]
        first = given[0] if given else top
        if top not in fields:
            allowed = ", ".join(fields)
            self._refuse_key(first, values.get(first), f"Use one of the keys {allowed}.")
        name, field = fields[top]
        annotation = field.annotation
        if annotation is None:
            return
        partial: Optional[Type[HarnessSection]] = None
        try:
            if isinstance(annotation, type) and issubclass(annotation, HarnessSection):
                try:
                    annotation.model_validate(data)
                except SEHarnessConfigMissingKey:
                    partial = annotation
            else:
                validator = getattr(HarnessConfig, f"validate_{name}", None)
                checked = validator(data) if validator is not None else data
                create_model("Probe", value=(annotation, ...)).model_validate({"value": checked})
        except (SEException, ValidationError, ValueError) as error:
            self.logger.debug("The section %s was refused: %s.", top, type(error).__name__)
            self._refuse_key(first, values.get(first, data), "Use a value the harness.yaml schema accepts.", error)
        if partial is not None:
            self._check_leaves(partial, top, data, values)

    def _replace(self, text: str, path: Path) -> None:
        """Write text to a temporary file beside the target, then move it onto the target.

        Args:
            text (str): The YAML text to write.
            path (Path): The file to replace.

        Raises:
            SEHarnessFileUnwritable: If the temporary file cannot be written or moved.

        Notes:
            - The temporary file is removed on any failure, and an existing target is left as it was.
            - Neither the text nor a value is logged.
        """
        temporary: Optional[Path] = None
        try:
            descriptor, name = mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            temporary = Path(name)
            self.logger.debug("Writing %s through the temporary file %s.", path, temporary.name)
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.replace(temporary, path)
        except OSError as error:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            reason = error.strerror or type(error).__name__
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEHarnessFileUnwritable(
                f"Cannot write {path}: {reason}.",
                "Check that the folder exists and that you may write to it.",
            ) from error

    def _settings_of(self, company: CompanyConfig) -> Dict[str, JsonValue]:
        """Build the mapping of the settings of a company level.

        Args:
            company (CompanyConfig): The company configuration.

        Returns:
            Dict[str, JsonValue]: The value of each setting, keyed by its name, in the entries' order.
        """
        self.logger.debug("Reading %d settings of the company level.", len(company.settings))
        return {entry.key: entry.value for entry in company.settings}

    def _check_routing(self, config: HarnessConfig) -> None:
        """Check that each tool of the orchestrator's routing is one of the AI tools.

        Args:
            config (HarnessConfig): The configuration, already validated by its models.

        Raises:
            SEOrchestratorConfigInvalidRouting: If a tool of ``orchestrator.routing`` is not an id of ``ai-tools``.

        Notes:
            - The refused tool is in the exception only, never in the log.
        """
        self.logger.debug("Checking the tools of the orchestrator routing.")
        if config.orchestrator is None or config.orchestrator.routing is None:
            return
        ids = [entry.id.value for entry in config.ai_tools]
        for tool in [entry.value for entry in config.orchestrator.routing]:
            if tool not in ids:
                names = ", ".join(ids) or "none"
                self.logger.error("Invalid harness configuration at orchestrator.routing.")
                raise SEOrchestratorConfigInvalidRouting(
                    f"Invalid orchestrator.routing tool: {tool!r}.",  # noqa: E501
                    f"Must be one of the tools of ai-tools: {names}.",
                )

    def _refuse_locked(self, value: JsonValue, prefix: str, company: CompanyConfig) -> None:
        """Refuse every key of the project's data that sets a locked key path.

        Args:
            value (JsonValue): A value of the project's data.
            prefix (str): The dotted path of the value, empty at the root.
            company (CompanyConfig): The company configuration that locks the paths.

        Raises:
            SECompanyLevelLockedKeyError: If a key is locked, or is above a locked path and holds no mapping.

        Notes:
            - A value that is no mapping, above a locked path, would replace the locked key with its parent.
        """
        self.logger.debug("Looking for a locked key under %r.", prefix)
        if not isinstance(value, dict):
            return
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            replaces = not isinstance(item, dict) and any(locked.startswith(f"{path}.") for locked in company.locked)
            if company.is_locked(path) or replaces:
                self.logger.error("Refused the locked key %s.", path)
                raise SECompanyLevelLockedKeyError(
                    f"Invalid {path}: it is locked by the company level {company.source}.",
                    "Remove the key from harness.yaml, or ask for the lock to be lifted in the company repository.",
                )
            self._refuse_locked(item, path, company)

    def _overlay(self, base: Dict[str, JsonValue], top: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Merge two mappings at every depth, the top one winning per key.

        Args:
            base (Dict[str, JsonValue]): The mapping below.
            top (Dict[str, JsonValue]): The mapping above.

        Returns:
            Dict[str, JsonValue]: The merged copy, a list or a scalar of the top replacing the one below whole.
        """
        self.logger.debug("Merging %d keys over %d.", len(top), len(base))
        merged = deepcopy(base)
        for key, value in top.items():
            below = merged.get(key)
            if isinstance(below, dict) and isinstance(value, dict):
                merged[key] = self._overlay(below, value)
            else:
                merged[key] = deepcopy(value)
        return merged

    def _configure(self, path: Path, data: JsonValue) -> HarnessConfig:
        """Validate the data of a file, under its company level when it extends one.

        Args:
            path (Path): The file the data comes from, beside which the lock and the pack store are.
            data (JsonValue): The parsed data of the file.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEInvalidHarnessConfigException: If ``extends`` or the resolved data is invalid.
            SECompanyLevelError: If the company level cannot be read or applied.
        """
        if not isinstance(data, dict) or "extends" not in data:
            self.logger.debug("%s extends no company level.", path)
            return self.validate(data)
        text = HarnessConfig.model_construct().validate_extends(data["extends"])
        company = None
        if text is not None:
            self.logger.debug("Reading the company level of %s.", path)
            company = CompanyLevelFile(path.parent).read(CompanyReference.model_validate(text))
        return self.resolve(data, company)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, path: Path) -> HarnessConfig:
        """Load and validate a harness.yaml file.

        Args:
            path (Path): The file to load.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path cannot be read as UTF-8 text.
            SEHarnessFileUnparsable: If the text is not valid YAML.
            SEInvalidHarnessConfigException: If the data is invalid, its cause naming the path.
            SEOrchestratorConfigInvalidRouting: If a routed tool is not in ``ai-tools``, its cause naming the path.
            SECompanyLevelError: If the file extends a company level that cannot be read or applied.
        """
        self.logger.debug("Loading %s.", path)
        text = self._read(path)
        data = self._parse(path, text)
        try:
            config = self._configure(path, data)
        except SEInvalidHarnessConfigException as error:
            location = error.location if isinstance(error, SEInvalidTeamConfigException) else ()
            line = People(path).find(text, location)
            where = f"{path}, line {line}" if line is not None else f"{path}"
            refused = type(error)(f"{where}: {error.cause}", error.action)
            if isinstance(refused, SEInvalidTeamConfigException):
                refused.location = location
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise refused from error
        self.logger.info("Loaded %s.", path)
        return config

    def read_data(self, path: Path) -> JsonValue:
        """Read and parse a harness.yaml file without validating it.

        Args:
            path (Path): The file to read.

        Returns:
            JsonValue: The parsed YAML, a dict for a mapping file and ``None`` for an empty file.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SEHarnessFileUnparsable: If the text is not valid YAML.

        Notes:
            - The file is never changed, and no value of it is logged.
        """
        self.logger.debug("Reading the data of %s.", path)
        return self._parse(path, self._read(path))

    def is_telemetry_on(self, path: Path) -> bool:
        """Tell whether harness.yaml turns the telemetry on, without ever failing.

        Args:
            path (Path): The file to read.

        Returns:
            bool: ``True`` only when the file is a readable UTF-8 YAML mapping whose ``telemetry`` key is exactly true.

        Notes:
            - Nothing is raised, written or logged above ``DEBUG``, so a missing or broken file changes no output.
            - **No value is logged**, only the type name of a failure.
        """
        self.logger.debug("Reading the telemetry key of %s.", path)
        try:
            data: JsonValue = yaml.safe_load(path.read_bytes().decode("utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.debug("The telemetry key of %s is off: %s.", path, type(error).__name__)
            return False
        return isinstance(data, dict) and data.get("telemetry") is True

    def validate(self, data: JsonValue) -> HarnessConfig:
        """Validate parsed data as a harness configuration.

        Args:
            data (JsonValue): The parsed content of a harness.yaml.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEInvalidHarnessConfigException: If a validation error escapes the models' own exceptions.
            SEOrchestratorConfigInvalidRouting: If a tool of ``orchestrator.routing`` is not an id of ``ai-tools``.
        """
        self.logger.debug("Validating the harness configuration.")
        try:
            config = HarnessConfig.model_validate(data)
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or "harness.yaml"
            self.logger.error("Invalid harness configuration at %s.", location)
            raise SEInvalidHarnessConfigException(
                f"Invalid {location}.",
                "Check the field against the harness.yaml schema.",
            ) from error
        self._check_routing(config)
        return config

    def resolve(self, data: JsonValue, company: Optional[CompanyConfig]) -> HarnessConfig:
        """Validate a project's data over the settings of its company level.

        Args:
            data (JsonValue): The parsed content of the project's harness.yaml.
            company (Optional[CompanyConfig]): The company configuration, or ``None`` when there is none.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SECompanyLevelCredentialError: If the company settings hold a credential.
            SECompanyLevelLockedKeyError: If the project sets a key the company locked.
            SEInvalidHarnessConfigException: If the resolved data is invalid.
            SEOrchestratorConfigInvalidRouting: If a tool of ``orchestrator.routing`` is not an id of ``ai-tools``.
        """
        if company is None:
            self.logger.debug("Resolving without a company level.")
            return self.validate(data)
        settings = self._settings_of(company)
        found = self._find_credential(settings, "")
        if found:
            self.logger.error("Refused the credential key %s of the company level.", found)
            raise SECompanyLevelCredentialError(
                f"Invalid {found} of the company level {company.source}: it names a credential.",
                "Remove the credential from the company repository and name its keyring entry in a key ending '-key'.",
            )
        if not isinstance(data, dict):
            self.logger.debug("The project's data is no mapping, so nothing is merged.")
            return self.validate(data)
        self._refuse_locked(data, "", company)
        return self.validate(self._overlay(settings, data))

    def dump(self, config: HarnessSection) -> str:
        """Render a model as YAML text.

        Args:
            config (HarnessSection): The model to render.

        Returns:
            str: The YAML text, keys in the model's order, ending with one line end.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential.
        """
        self.logger.debug("Dumping %s to YAML.", type(config).__name__)
        data = config.model_dump(mode="json", exclude_none=True)
        path = self._find_credential(data, "")
        if path:
            self.logger.error("Refused to write the credential key %s of %s.", path, type(config).__name__)
            raise SEHarnessConfigCredential(
                f"Invalid {path}: harness.yaml never holds a credential.",
                "Keep the credential in the keyring and name its entry in a key ending '-key'.",
            )
        return yaml.safe_dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096)

    def write(self, config: HarnessSection, path: Path) -> None:
        """Write a model to harness.yaml.

        Args:
            config (HarnessSection): The model to write.
            path (Path): The file to write.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential, and then nothing is written.
            SEHarnessFileUnwritable: If the file cannot be written.
        """
        text = self.dump(config)
        self._replace(text, path)
        self.logger.info("Wrote %s.", path)

    def write_keys(self, values: Mapping[str, JsonValue], path: Path) -> bool:
        """Set dotted keys of harness.yaml, validate the sections changed and write the file if it changed.

        Args:
            values (Mapping[str, JsonValue]): The dotted keys, such as ``git.host``, and their values.
            path (Path): The file to update, created when it does not exist.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it already held every value.

        Raises:
            SEHarnessFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SEHarnessFileUnparsable: If the text is not valid YAML.
            SEHarnessFileKeyInvalid: If the file is no mapping, a path goes through a value that is not a mapping,
                a top-level key is not a field of HarnessConfig, or a section is refused by its model.
            SEHarnessConfigCredential: If a key of the result names a credential, and then nothing is written.
            SEHarnessFileUnwritable: If the file cannot be written.

        Notes:
            - Existing keys keep their order, and new top-level keys follow in the order given.
            - **No value is logged**, only the path and the names of the keys.
        """
        self.logger.debug("Writing %d keys to %s.", len(values), path)
        read: JsonValue = self.read_data(path) if path.exists() else None
        current = {} if read is None else read
        if not isinstance(current, dict):
            self.logger.error("The file %s holds no mapping.", path)
            raise SEHarnessFileKeyInvalid(
                f"Invalid {path}: it holds no mapping.",
                "Make the file a mapping of harness.yaml keys, or remove it.",
            )
        telemetry = values.get("telemetry", True)
        if not isinstance(telemetry, bool):
            self._refuse_key("telemetry", telemetry, "Use true or false.")
        merged = self._merge(current, values)
        found = self._find_credential(merged, "")
        if found:
            self.logger.error("Refused to write the credential key %s to %s.", found, path)
            raise SEHarnessConfigCredential(
                f"Invalid {found}: harness.yaml never holds a credential.",
                "Keep the credential in the keyring and name its entry in a key ending '-key'.",
            )
        changed: List[str] = [top for top, section in merged.items() if top not in current or current[top] != section]
        for top in changed:
            self._check_section(top, merged[top], values)
        if merged == current and path.exists():
            self.logger.info("%s already holds every key.", path)
            return False
        if not values:
            return False
        self._replace(
            yaml.safe_dump(merged, allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096), path
        )
        self.logger.info("Wrote %d keys to %s.", len(values), path)
        return True
