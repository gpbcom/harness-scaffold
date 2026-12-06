from __future__ import annotations

from typing import List

from tests.conventions.catalog.convention_rule import ConventionRule
from tests.conventions.scanners.annotations.any_object_scanner import AnyObjectScanner
from tests.conventions.scanners.annotations.builtin_generic_scanner import BuiltinGenericScanner
from tests.conventions.scanners.annotations.unannotated_scanner import UnannotatedScanner
from tests.conventions.scanners.annotations.union_scanner import UnionScanner
from tests.conventions.scanners.banners.async_order_scanner import AsyncOrderScanner
from tests.conventions.scanners.banners.banner_name_scanner import BannerNameScanner
from tests.conventions.scanners.banners.banner_order_scanner import BannerOrderScanner
from tests.conventions.scanners.banners.banner_shape_scanner import BannerShapeScanner
from tests.conventions.scanners.banners.internal_helper_scanner import InternalHelperScanner
from tests.conventions.scanners.commands.argv_scanner import ArgvScanner
from tests.conventions.scanners.commands.command_line_library_scanner import CommandLineLibraryScanner
from tests.conventions.scanners.commands.command_logic_scanner import CommandLogicScanner
from tests.conventions.scanners.docstrings.attribute_docstring_scanner import AttributeDocstringScanner
from tests.conventions.scanners.docstrings.docstring_completeness_scanner import DocstringCompletenessScanner
from tests.conventions.scanners.docstrings.docstring_section_scanner import DocstringSectionScanner
from tests.conventions.scanners.docstrings.missing_docstring_scanner import MissingDocstringScanner
from tests.conventions.scanners.entities.class_per_entity_scanner import ClassPerEntityScanner
from tests.conventions.scanners.entities.sibling_folder_scanner import SiblingFolderScanner
from tests.conventions.scanners.enumerations.enum_folder_scanner import EnumFolderScanner
from tests.conventions.scanners.enumerations.enum_order_scanner import EnumOrderScanner
from tests.conventions.scanners.enumerations.enum_placement_scanner import EnumPlacementScanner
from tests.conventions.scanners.enumerations.enum_test_scanner import EnumTestScanner
from tests.conventions.scanners.enumerations.enum_unique_scanner import EnumUniqueScanner
from tests.conventions.scanners.exceptions.exception_export_scanner import ExceptionExportScanner
from tests.conventions.scanners.exceptions.exception_name_scanner import ExceptionNameScanner
from tests.conventions.scanners.exceptions.exception_shape_scanner import ExceptionShapeScanner
from tests.conventions.scanners.imports.future_import_scanner import FutureImportScanner
from tests.conventions.scanners.imports.import_group_scanner import ImportGroupScanner
from tests.conventions.scanners.imports.import_placement_scanner import ImportPlacementScanner
from tests.conventions.scanners.layout.layer_import_scanner import LayerImportScanner
from tests.conventions.scanners.layout.pack_adapter_import_scanner import PackAdapterImportScanner
from tests.conventions.scanners.lifecycle.runnable_factory_scanner import RunnableFactoryScanner
from tests.conventions.scanners.lifecycle.runnable_scanner import RunnableScanner
from tests.conventions.scanners.lifecycle.task_node_scanner import TaskNodeScanner
from tests.conventions.scanners.loggers.logger_passed_scanner import LoggerPassedScanner
from tests.conventions.scanners.logs.lazy_log_scanner import LazyLogScanner
from tests.conventions.scanners.logs.logger_argument_scanner import LoggerArgumentScanner
from tests.conventions.scanners.logs.raise_log_scanner import RaiseLogScanner
from tests.conventions.scanners.logs.silent_function_scanner import SilentFunctionScanner
from tests.conventions.scanners.messages.message_line_scanner import MessageLineScanner
from tests.conventions.scanners.names.kebab_file_scanner import KebabFileScanner
from tests.conventions.scanners.names.kebab_value_scanner import KebabValueScanner
from tests.conventions.scanners.names.unit_name_scanner import UnitNameScanner
from tests.conventions.scanners.prose.british_spelling_scanner import BritishSpellingScanner
from tests.conventions.scanners.shape.class_per_file_scanner import ClassPerFileScanner
from tests.conventions.scanners.shape.classmethod_scanner import ClassmethodScanner
from tests.conventions.scanners.shape.entity_folder_scanner import EntityFolderScanner
from tests.conventions.scanners.shape.folder_limit_scanner import FolderLimitScanner
from tests.conventions.scanners.shape.module_level_scanner import ModuleLevelScanner
from tests.conventions.scanners.style.em_dash_scanner import EmDashScanner
from tests.conventions.scanners.style.encoding_scanner import EncodingScanner
from tests.conventions.scanners.style.except_name_scanner import ExceptNameScanner
from tests.conventions.scanners.style.print_scanner import PrintScanner
from tests.conventions.scanners.style.pytest_file_scanner import PytestFileScanner


class RuleCatalog:
    """Every rule of AGENT.md that a convention test enforces, with its scanner and its broken fixture."""

    def rules(self) -> List[ConventionRule]:
        return [
            ConventionRule("one-class-per-file", ClassPerFileScanner, "pkg/two_classes.py"),
            ConventionRule("one-class-per-entity", ClassPerEntityScanner, "OrderReader, OrderWriter"),
            ConventionRule("files-per-folder", FolderLimitScanner, "src/hscaffold/crowded"),
            ConventionRule("entity-folders", EntityFolderScanner, "config/profiles/connection.py"),
            ConventionRule("sibling-folders", SiblingFolderScanner, "src/hscaffold/managed: order_lines, orders"),
            ConventionRule("module-level-code", ModuleLevelScanner, "pkg/limit.py"),
            ConventionRule("no-classmethod", ClassmethodScanner, "pkg/factory.py"),
            ConventionRule("enum-placement", EnumPlacementScanner, "pkg/status.py"),
            ConventionRule("enum-order", EnumOrderScanner, "pkg/enums.py"),
            ConventionRule("enum-unique", EnumUniqueScanner, "pkg/enums.py"),
            ConventionRule("enum-tests", EnumTestScanner, "pkg/enums.py"),
            ConventionRule("kebab-case-values", KebabValueScanner, "'claude_code'"),
            ConventionRule("kebab-case-files", KebabFileScanner, "pkg/release_notes.md"),
            ConventionRule("enum-folder", EnumFolderScanner, "src/hscaffold/enums"),
            ConventionRule("exception-names", ExceptionNameScanner, "BadError"),
            ConventionRule("exception-shape", ExceptionShapeScanner, "oops.py"),
            ConventionRule("exception-exports", ExceptionExportScanner, "does not export SEConfigError"),
            ConventionRule("internal-helper-names", InternalHelperScanner, "Helper.public"),
            ConventionRule("banner-order", BannerOrderScanner, "Helper puts Public"),
            ConventionRule("banner-shape", BannerShapeScanner, "pkg/dashed.py"),
            ConventionRule("banner-names", BannerNameScanner, "the Validators banner"),
            ConventionRule("async-after-sync", AsyncOrderScanner, "Helper.second"),
            ConventionRule("future-import", FutureImportScanner, "pkg/plain.py"),
            ConventionRule("import-groups", ImportGroupScanner, "belongs under # Standard library imports"),
            ConventionRule("import-placement", ImportPlacementScanner, "not at the top"),
            ConventionRule("union-pipe", UnionScanner, "union written with |"),
            ConventionRule("any-object", AnyObjectScanner, "Any"),
            ConventionRule("builtin-generics", BuiltinGenericScanner, "list[str]"),
            ConventionRule("unannotated", UnannotatedScanner, "lacks annotations: x, return"),
            ConventionRule("missing-docstring", MissingDocstringScanner, "Plain has no docstring"),
            ConventionRule("docstring-sections", DocstringSectionScanner, "Some prose"),
            ConventionRule("docstring-completeness", DocstringCompletenessScanner, "Args: missing x"),
            ConventionRule(
                "attribute-docs", AttributeDocstringScanner, "Order does not list under Attributes: ['lines']"
            ),
            ConventionRule("logger-argument", LoggerArgumentScanner, "Worker"),
            ConventionRule("logger-not-passed", LoggerPassedScanner, "pkg/builder.py"),
            ConventionRule("lazy-log", LazyLogScanner, "not lazy"),
            ConventionRule("raise-log", RaiseLogScanner, "no ERROR log"),
            ConventionRule("silent-function", SilentFunctionScanner, "logs nothing"),
            ConventionRule("runnable-lifecycle", RunnableScanner, "uses start or stop"),
            ConventionRule("task-node", TaskNodeScanner, "CheckNode"),
            ConventionRule("runnable-factory", RunnableFactoryScanner, "pkg/launcher.py:12 builds the runnable Job"),
            ConventionRule("command-line-library", CommandLineLibraryScanner, "imports typer"),
            ConventionRule("sys-argv", ArgvScanner, "reads sys.argv"),
            ConventionRule("command-logic", CommandLogicScanner, "holds logic: If"),
            ConventionRule("pack-adapter-imports", PackAdapterImportScanner, "imports packs/typescript"),
            ConventionRule("layer-imports", LayerImportScanner, "models imports hscaffold.registry"),
            ConventionRule("file-encoding", EncodingScanner, "open has no encoding"),
            ConventionRule("except-name", ExceptNameScanner, "named e"),
            ConventionRule("em-dash", EmDashScanner, "em dash"),
            ConventionRule("message-lines", MessageLineScanner, "pkg/order_check.py:20 holds two sentences"),
            ConventionRule("british-english", BritishSpellingScanner, "American 'Initialize'"),
            ConventionRule("unit-names", UnitNameScanner, "timeout is a duration or a size without its unit"),
            ConventionRule("print-call", PrintScanner, "calls print"),
            ConventionRule("pytest-files", PytestFileScanner, "tests/test_something.py"),
        ]

    def rule_ids(self) -> List[str]:
        return [rule.rule_id for rule in self.rules()]
