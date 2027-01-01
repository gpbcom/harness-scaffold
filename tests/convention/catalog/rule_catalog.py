from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from tests.convention.catalog.form.form import RuleForm
from tests.convention.catalog.rule import ConventionRule
from tests.convention.scanner.agent.run_path import AgentRunPathScanner
from tests.convention.scanner.annotation.any_object import AnyObjectScanner
from tests.convention.scanner.annotation.builtin_generic import BuiltinGenericScanner
from tests.convention.scanner.annotation.raw_dict import PublicRawDictScanner
from tests.convention.scanner.annotation.unannotated import UnannotatedScanner
from tests.convention.scanner.annotation.union import UnionScanner
from tests.convention.scanner.banner.async_order import AsyncOrderScanner
from tests.convention.scanner.banner.internal_helper import InternalHelperScanner
from tests.convention.scanner.banner.name import BannerNameScanner
from tests.convention.scanner.banner.order import BannerOrderScanner
from tests.convention.scanner.banner.shape import BannerShapeScanner
from tests.convention.scanner.command.argv import ArgvScanner
from tests.convention.scanner.command.line_library import CommandLineLibraryScanner
from tests.convention.scanner.command.logic import CommandLogicScanner
from tests.convention.scanner.coroutine.sleep import AsyncSleepScanner
from tests.convention.scanner.docstring.attribute_docstring import AttributeDocstringScanner
from tests.convention.scanner.docstring.completeness import DocstringCompletenessScanner
from tests.convention.scanner.docstring.missing_docstring import MissingDocstringScanner
from tests.convention.scanner.docstring.section import DocstringSectionScanner
from tests.convention.scanner.entity.class_per_entity import ClassPerEntityScanner
from tests.convention.scanner.entity.sibling_folder import SiblingFolderScanner
from tests.convention.scanner.enumeration.enum_folder import EnumFolderScanner
from tests.convention.scanner.enumeration.enum_order import EnumOrderScanner
from tests.convention.scanner.enumeration.enum_placement import EnumPlacementScanner
from tests.convention.scanner.enumeration.enum_tests import EnumTestScanner
from tests.convention.scanner.enumeration.enum_unique import EnumUniqueScanner
from tests.convention.scanner.exception.export import ExceptionExportScanner
from tests.convention.scanner.exception.name import ExceptionNameScanner
from tests.convention.scanner.exception.shape import ExceptionShapeScanner
from tests.convention.scanner.field.model_dict import ModelDictFieldScanner
from tests.convention.scanner.git.call import GitCallScanner
from tests.convention.scanner.importing.future_import import FutureImportScanner
from tests.convention.scanner.importing.group import ImportGroupScanner
from tests.convention.scanner.importing.placement import ImportPlacementScanner
from tests.convention.scanner.layout.data_placement import DataPlacementScanner
from tests.convention.scanner.layout.layer_import import LayerImportScanner
from tests.convention.scanner.layout.pack_adapter_import import PackAdapterImportScanner
from tests.convention.scanner.lifecycle.async_test import AsyncTestScanner
from tests.convention.scanner.lifecycle.process import ProcessScanner
from tests.convention.scanner.lifecycle.runnable import RunnableScanner
from tests.convention.scanner.lifecycle.runnable_factory import RunnableFactoryScanner
from tests.convention.scanner.lifecycle.task_node import TaskNodeScanner
from tests.convention.scanner.log.lazy_log import LazyLogScanner
from tests.convention.scanner.log.logger_argument import LoggerArgumentScanner
from tests.convention.scanner.log.raise_log import RaiseLogScanner
from tests.convention.scanner.log.silent_function import SilentFunctionScanner
from tests.convention.scanner.logger.passed import LoggerPassedScanner
from tests.convention.scanner.message.line import MessageLineScanner
from tests.convention.scanner.name.folder import FolderNameScanner
from tests.convention.scanner.name.kebab_file import KebabFileScanner
from tests.convention.scanner.name.kebab_value import KebabValueScanner
from tests.convention.scanner.name.unit_name import UnitNameScanner
from tests.convention.scanner.prose.british_spelling import BritishSpellingScanner
from tests.convention.scanner.shape.class_per_file import ClassPerFileScanner
from tests.convention.scanner.shape.classmethod import ClassmethodScanner
from tests.convention.scanner.shape.entity_folder import EntityFolderScanner
from tests.convention.scanner.shape.folder_limit import FolderLimitScanner
from tests.convention.scanner.shape.module_level import ModuleLevelScanner
from tests.convention.scanner.style.em_dash import EmDashScanner
from tests.convention.scanner.style.encoding import EncodingScanner
from tests.convention.scanner.style.except_name import ExceptNameScanner
from tests.convention.scanner.style.print import PrintScanner
from tests.convention.scanner.style.pytest_file import PytestFileScanner


class RuleCatalog:
    """Every rule of AGENT.md that a convention test enforces, with its scanner and its broken fixture."""

    def rules(self) -> List[ConventionRule]:
        return [
            ConventionRule("one-class-per-file", ClassPerFileScanner, "pkg/two_classes.py"),
            ConventionRule("one-class-per-entity", ClassPerEntityScanner, "OrderReader, OrderWriter"),
            ConventionRule("files-per-folder", FolderLimitScanner, "src/hscaffold/crowded"),
            ConventionRule("entity-folders", EntityFolderScanner, "config/profiles/profile_connection.py"),
            ConventionRule(
                "sibling-folders", SiblingFolderScanner, "src/hscaffold/engine/managed: order_lines, orders"
            ),
            ConventionRule("module-level-code", ModuleLevelScanner, "pkg/limit.py"),
            ConventionRule("no-classmethod", ClassmethodScanner, "pkg/factory.py"),
            ConventionRule("enum-placement", EnumPlacementScanner, "pkg/status.py"),
            ConventionRule("enum-order", EnumOrderScanner, "pkg/enums.py"),
            ConventionRule("enum-unique", EnumUniqueScanner, "pkg/enums.py"),
            ConventionRule("enum-tests", EnumTestScanner, "pkg/enums.py"),
            ConventionRule("kebab-case-values", KebabValueScanner, "'claude_code'"),
            ConventionRule("folder-names", FolderNameScanner, "src/hscaffold/git_hosts holds several words"),
            ConventionRule("kebab-case-files", KebabFileScanner, "pkg/release_notes.md"),
            ConventionRule("data-placement", DataPlacementScanner, "pkg/settings.yaml"),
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
            ConventionRule("public-raw-dict", PublicRawDictScanner, "packaging/release/answer.py"),
            ConventionRule("model-dict-field", ModelDictFieldScanner, "src/hscaffold/model/order/order.py"),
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
            ConventionRule(
                "process-runnable",
                ProcessScanner,
                "outside",
                forms=(
                    RuleForm("subprocess", "src/hscaffold/pkg/probe.py:12 starts a process with subprocess.run"),
                    RuleForm("packaging-process", "packaging/release/tool.py:12 starts a process with subprocess.run"),
                    RuleForm(
                        "urlopen",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with urllib.request.urlopen",
                    ),
                    RuleForm(
                        "http-connection",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPConnection",
                    ),
                    RuleForm(
                        "https-connection",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with http.client.HTTPSConnection",
                    ),
                    RuleForm(
                        "httpx-async-client",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.AsyncClient",
                    ),
                    RuleForm(
                        "httpx-client",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with httpx.Client",
                    ),
                    RuleForm(
                        "open-connection",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.open_connection",
                    ),
                    RuleForm(
                        "start-server",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with asyncio.start_server",
                    ),
                    RuleForm(
                        "socket",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with socket.socket",
                    ),
                    RuleForm(
                        "create-connection",
                        "src/hscaffold/pkg/fetch.py:12 does network input and output with socket.create_connection",
                    ),
                    RuleForm(
                        "thread",
                        "src/hscaffold/pkg/background.py:12 starts a thread or a pool with threading.Thread",
                    ),
                    RuleForm(
                        "thread-pool",
                        "src/hscaffold/pkg/telemetry.py:12 "
                        "starts a thread or a pool with concurrent.futures.ThreadPoolExecutor",
                    ),
                    RuleForm(
                        "process-pool",
                        "src/hscaffold/pkg/pool.py:12 "
                        "starts a thread or a pool with concurrent.futures.ProcessPoolExecutor",
                    ),
                    RuleForm(
                        "to-thread",
                        "src/hscaffold/pkg/exchange.py:12 starts a thread or a pool with asyncio.to_thread",
                    ),
                    RuleForm(
                        "run-in-executor",
                        "src/hscaffold/pkg/loop.py:12 starts a thread or a pool with run_in_executor",
                    ),
                ),
            ),
            ConventionRule(
                "agent-run-path",
                AgentRunPathScanner,
                "against the one agent path",
                forms=(
                    RuleForm("run-factory", "src/hscaffold/module/pkg/drafter.py:12 calls AgentRunFactory"),
                    RuleForm("run", "src/hscaffold/extension/pkg/runner.py:12 calls AgentRun"),
                    RuleForm("request", "src/hscaffold/core/pkg/asker.py:12 calls AgentRequest"),
                    RuleForm("tier", "src/hscaffold/module/pkg/drafter.py:4 names AgentTier"),
                    RuleForm("tool", "src/hscaffold/module/pkg/drafter.py:4 names AgentTool"),
                    RuleForm("tier-constant", "src/hscaffold/module/pkg/drafter.py:10 Drafter.TIER is a tier constant"),
                ),
            ),
            ConventionRule(
                "async-sleep",
                AsyncSleepScanner,
                "blocks the event loop",
                forms=(
                    RuleForm("time-sleep", "src/hscaffold/pkg/waiter.py:12 wait blocks the event loop with time.sleep"),
                    RuleForm(
                        "imported-sleep",
                        "packaging/release/waiter.py:12 wait blocks the event loop with time.sleep",
                    ),
                ),
            ),
            ConventionRule("git-command", GitCallScanner, "starts git outside GitCommand"),
            ConventionRule("command-line-library", CommandLineLibraryScanner, "imports typer"),
            ConventionRule("sys-argv", ArgvScanner, "reads sys.argv"),
            ConventionRule("command-logic", CommandLogicScanner, "holds logic: If"),
            ConventionRule("pack-adapter-imports", PackAdapterImportScanner, "imports pack/typescript"),
            ConventionRule("layer-imports", LayerImportScanner, "model imports hscaffold.extension.registry"),
            ConventionRule("file-encoding", EncodingScanner, "open has no encoding"),
            ConventionRule("except-name", ExceptNameScanner, "named e"),
            ConventionRule("em-dash", EmDashScanner, "em dash"),
            ConventionRule("message-lines", MessageLineScanner, "pkg/order_check.py:20 holds two sentences"),
            ConventionRule("british-english", BritishSpellingScanner, "American 'Initialize'"),
            ConventionRule("unit-names", UnitNameScanner, "timeout is a duration or a size without its unit"),
            ConventionRule("print-call", PrintScanner, "calls print"),
            ConventionRule("pytest-files", PytestFileScanner, "tests/test_something.py"),
            ConventionRule("async-test", AsyncTestScanner, "test_fetch.py:5 test_the_answer_is_read is an async test"),
        ]

    def rule_ids(self) -> List[str]:
        return [rule.rule_id for rule in self.rules()]
