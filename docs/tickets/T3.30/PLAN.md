# 🎫 T3.30: Every write approved by the person, never into the engine's own repository

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📌 REQ-T07-06](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)
- [📌 REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)
- [📌 REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📏 BR-F3-09](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md)
- [📌 REQ-T07-08](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)
- [📜 D49 Nothing is written without the person's approval, nor into the engine's own repository](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)
- [📝 UC-F3-01 Upgrade the engine and the managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.30 in 19 tasks across 3 waves. Wave 1 has 8 test-writer tasks, one per behaviour. Wave 2 builds the code:
- the change-set models in model/module/lifecycle/approval/change/
- WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff in module/lifecycle/approval/ and module/lifecycle/exception/
- ChangeSetApproval in module/lifecycle/approval/change/
- the dogfooding refusal and the WriteApproval call in Upgrade, and the refusal in Uninstall
- the guard-confirm hook name in model/module/rule/hook/
- GuardConfirmHook in module/rule/hook/guard/confirm/ and in HookFlow
- the wiring for the four tools: the base mapping plus Claude Code in one task, and Codex, Cursor and Gemini CLI in another. Each tool's template calls the new hook at the same event as guard-git.

Wave 3 has 3 doc-writer tasks for the leaf READMEs that are not containers: lifecycle, rule, the four adapters and conf.

No task touches a file held by T3.37, T5.26 or T7.01. Because of that, the `dogfooding` field cannot go into HarnessConfig, which T3.37 holds. The key is read from the raw harness.yaml instead (see assumptions). Container READMEs (extension/adapter/ai, module, model) are left to ticket_tree.py integrate.

The relayed user request ("Yes, claim and plan all 15") was addressed to the coordinator. This plan does nothing for it beyond planning T3.30.

## 🧐 Assumptions

- The ticket graph names T1.10 and T3.13 as prerequisites, so the hook catalogue and the existing `upgrade` are used as those tickets deliver them, not rebuilt here.
- The key `dogfooding`, the hook name `guard-confirm` and the way the engine recognises its own repository (the project name in `pyproject.toml` and the `origin` remote) are Proposed in the specifications, taken as written.
- Dogfooding is allowed only once P5 has replaced the bootstrap harness, as BR-F3-09 says, so this ticket keeps the refusal on in this repository.
- UC-F3-01 is linked as the use case the approval applies to because BR-F3-08 and BR-F3-09 list it and the roadmap row names `upgrade`; the roadmap row names no use case itself.
- BR-F3-08, BR-F3-09, REQ-T07-08 and REQ-T08-07 are still Proposed and wait for the owner's confirmation of their "(Proposed)" items.
- The environment marker for tools with no hooks (REQ-T08-07, criterion 4) is Proposed and not in the roadmap row, so it is left out of the acceptance criteria.
- The `dogfooding` key of BR-F3-09 belongs in HarnessConfig (src/hscaffold/model/core/config/harness/config/config.py), but T3.37 holds that file, so no task changes it. OwnRepositoryGuard reads the key from the raw harness.yaml with HarnessConfigFile().read_data(). Until a follow-up adds the field after T3.37 merges, HarnessConfig (extra="forbid") still refuses a harness.yaml that sets `dogfooding: true`. That keeps dogfooding off, which BR-F3-09 requires until P5 anyway. Criteria 4, 5 and 7 need no such key.
- How the engine recognises its own repository is Proposed in BR-F3-09: the project name in pyproject.toml and the origin remote. Taken as: the [project] name is `harness-scaffold`, and the origin remote's repository name is `harness-scaffold`, whatever the host or owner. With no origin, no Git or a Git failure, the name alone decides and the command is refused, the conservative side.
- The refusal is wired into `upgrade` (unless --scope global, whose files are in the home folder) and into `uninstall --scope project`, dry runs included, and into every change set. `init`, the spec folder generation and the skill install are outside the ticket's areas (module/lifecycle/approval, module/rule/hook/guard) and are not wired here.
- REQ-T07-08 names "the Git hooks" without a folder. The folders allowed in a change set are `.claude/`, `.github/` and the Git hook places UC-F2-04 lists: `.githooks/`, `.husky/` and `.git/hooks/`. The manifest is written by Generation.
- A change set is built from the files a rule or a pack calls for, handed over by its caller, and tested as REQ-T07-08's Tests section says. Making `hscaffold rule add` and `hscaffold pack add` build one is outside the ticket's areas and left out.
- guard-confirm belongs to the Tickets module, as REQ-T13-01's table says. It is wired at the event and matcher of guard-git for each of the four tools that have a hook mapping (Claude Code, Codex, Cursor, Gemini CLI), with Cursor's failing closed. Claude Code's CI settings stay with guard-role only, as REQ-T13-01's measure says (six local hooks plus one in CI).
- REQ-T08-07 says "an equivalent flag" without listing any. `-y` and `--yes=<value>` count as equivalent. hscaffold is recognised by the base name of any word, which also covers `uv run hscaffold`, `uvx hscaffold` and `python -m hscaffold`.
- REQ-T08-07's recording of the attempt as an event, its environment marker for tools with no hooks (criterion 4) and its skill confirmation (criterion 3) are Proposed and not in TICKET.md's acceptance criteria. They are left out. The refusal is logged at INFO by GuardHook._refusal.
- Declining a change set exits 0, and no terminal with no --yes exits 1, as REQ-T07-06 criteria 2 and 4 say. Upgrade keeps its own messages and exit codes and only takes its write answer from WriteApproval.confirm, so its built behaviour does not change (D47).
- The container READMEs (src/hscaffold/extension/adapter/ai/README.md, src/hscaffold/module/README.md, src/hscaffold/model/README.md) belong to no task and are redrawn by ticket_tree.py integrate (TKT-29). src/hscaffold/command/README.md, which lists the hook names, is held by T3.37 and T7.01 and is not changed.
- The relayed user request ("Yes, claim and plan all 15") was addressed to the coordinator. This planner only plans T3.30 and changed nothing for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K13](#k13) | 3 of 3 |
| 3 | [K11](#k11), [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | 5 of 5 |
| 4 | [K17](#k17), [K18](#k18), [K19](#k19) | 3 of 3 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the change-set models (RequiredChange, RequiredChangeSet, ChangeCaller) | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of ChangeSetApproval: one previewed change set for a new rule or a new pack | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the dogfooding refusal in upgrade and uninstall | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the guard-confirm hook name and its event | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the guard-confirm hook and of the seven-hook catalogue in HookFlow | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the hook contract and the base mapping for guard-confirm | 🧪 test-writer | none | [K15](#k15), [K16](#k16) |
| 1 | [K08](#k08) Tests of each adapter's templates for guard-confirm | 🧪 test-writer | none | [K15](#k15), [K16](#k16) |
| 2 | [K09](#k09) Change-set models: RequiredChange, RequiredChangeSet, ChangeCaller | 🐍 implementer | [K01](#k01) | [K11](#k11), [K17](#k17) |
| 2 | [K10](#k10) WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff | 🐍 implementer | [K02](#k02) | [K11](#k11), [K12](#k12), [K17](#k17) |
| 2 | [K13](#k13) HookName.GUARD_CONFIRM and its HookEvent kind | 🐍 implementer | [K05](#k05) | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |
| 3 | [K11](#k11) ChangeSetApproval: preview, confirm and write one change set | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K17](#k17) |
| 3 | [K12](#k12) Upgrade and uninstall refuse the engine's own repository, and Upgrade confirms through WriteApproval | 🐍 implementer | [K04](#k04), [K10](#k10) | [K17](#k17) |
| 3 | [K14](#k14) GuardConfirmHook and the seventh hook of HookFlow | 🐍 implementer | [K06](#k06), [K13](#k13) | [K18](#k18) |
| 3 | [K15](#k15) Wire guard-confirm in the base mapping and in Claude Code | 🐍 implementer | [K07](#k07), [K08](#k08), [K13](#k13) | [K19](#k19) |
| 3 | [K16](#k16) Wire guard-confirm in Codex, Cursor and Gemini CLI | 🐍 implementer | [K07](#k07), [K08](#k08), [K13](#k13) | [K19](#k19) |
| 4 | [K17](#k17) READMEs of module/lifecycle and model/module/lifecycle | 📝 doc-writer | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |
| 4 | [K18](#k18) READMEs of module/rule and model/module/rule | 📝 doc-writer | [K13](#k13), [K14](#k14) | none |
| 4 | [K19](#k19) READMEs of the four AI tool adapters and of conf/ | 📝 doc-writer | [K15](#k15), [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the change-set models (RequiredChange, RequiredChangeSet, ChangeCaller)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of ChangeSetApproval: one previewed change set for a new rule or a new pack"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the dogfooding refusal in upgrade and uninstall"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the guard-confirm hook name and its event"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the guard-confirm hook and of the seven-hook catalogue in HookFlow"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the hook contract and the base mapping for guard-confirm"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of each adapter's templates for guard-confirm"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Change-set models: RequiredChange, RequiredChangeSet, ChangeCaller"]:::implementer
    K10["K10 · 🐍 implementer<br/>WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff"]:::implementer
    K13["K13 · 🐍 implementer<br/>HookName.GUARD_CONFIRM and its HookEvent kind"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>ChangeSetApproval: preview, confirm and write one change set"]:::implementer
    K12["K12 · 🐍 implementer<br/>Upgrade and uninstall refuse the engine's own repository, and Upgrade confirms through WriteApproval"]:::implementer
    K14["K14 · 🐍 implementer<br/>GuardConfirmHook and the seventh hook of HookFlow"]:::implementer
    K15["K15 · 🐍 implementer<br/>Wire guard-confirm in the base mapping and in Claude Code"]:::implementer
    K16["K16 · 🐍 implementer<br/>Wire guard-confirm in Codex, Cursor and Gemini CLI"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of module/lifecycle and model/module/lifecycle"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of module/rule and model/module/rule"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>READMEs of the four AI tool adapters and of conf/"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K05 --> K13
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K04 --> K12
  K10 --> K12
  K06 --> K14
  K13 --> K14
  K07 --> K15
  K08 --> K15
  K13 --> K15
  K07 --> K16
  K08 --> K16
  K13 --> K16
  K09 --> K17
  K10 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K18
  K14 --> K18
  K15 --> K19
  K16 --> K19
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the change-set models (RequiredChange, RequiredChangeSet, ChangeCaller)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/module/lifecycle/approval/change/test_change.py`
- `tests/model/module/lifecycle/approval/change/test_enums.py`
- `tests/model/module/lifecycle/approval/change/set/test_set.py`

**Done when:** `uv run ruff check` on the three files passes, and `uv run pytest tests/model/module/lifecycle/approval -n 2` fails only because hscaffold.model.module.lifecycle.approval does not exist yet (ImportError), not because of a syntax or fixture error.

**Brief:**

Write the tests of the models that hold one change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md, BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). The models do not exist yet: test the pinned interface exactly.

- test_change.py: one class TestRequiredChange with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Since no field has a default, test_defaults and test_none_becomes_the_default check that a missing or None field is refused. Also test that a path outside .claude/, .github/, .githooks/, .husky/ or .git/hooks/ (for example src/app.py or harness.yaml) raises SERequiredChangeOutsideHarness, and that each allowed folder passes. Use pytest.mark.parametrize for the bad values, each with its specific SE exception.
- test_enums.py: one class TestEnums for ChangeCaller (values pack and rule, kebab-case, @unique).
- set/test_set.py: one class TestRequiredChangeSet with the six model tests, plus: an empty list is refused, two changes with the same path raise SERequiredChangeSetDuplicatePath, and paths gives the sorted paths.

Build the ManagedFile with real values (for example path .claude/settings.json, tool claude-code, a valid ManagedFileKind, template claude/settings.json). AGENT.md test rules apply: no __init__.py, one Test class per file, sentence-style names, no unittest.mock, the specific exception in pytest.raises.

Interface (the tests and the code meet on it): Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.

hscaffold.model.module.lifecycle.approval.change.enums
- @unique class ChangeCaller(StrEnum): PACK = "pack", RULE = "rule" (what calls for a change).

hscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)
- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception
- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)
- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)
Each is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.

hscaffold.model.module.lifecycle.approval.change.change
- class RequiredChange(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root
  - content: str: the full text to write
  - summary: str: what the file adds or changes
  - caller: str: the id of the rule or the pack that calls for it
  - caller_kind: ChangeCaller
  - No field has a default.
  - validate_file (mode="before"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.
  - validate_content (mode="before"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.
  - validate_summary / validate_caller (mode="before"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.
  - validate_caller_kind (mode="before"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.
  - @model_validator(mode="after") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.

hscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)
- class SEInvalidRequiredChangeSetException(SEInvalidModelException)
- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)
- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)

hscaffold.model.module.lifecycle.approval.change.set.set
- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  - changes: List[RequiredChange]: at least one, kept in the order given
  - validate_changes (mode="before"): a non-empty list, else SERequiredChangeSetInvalidChanges
  - @model_validator(mode="after") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath
  - @property paths -> List[str]: the file paths, sorted

### <a id="k02"></a>K02: Tests of WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/approval/test_approval.py`
- `tests/module/lifecycle/approval/repository/test_repository.py`
- `tests/module/lifecycle/exception/test_lifecycle_errors.py`

**Done when:** `uv run ruff check` on the three files passes, and `uv run pytest tests/module/lifecycle/approval/test_approval.py tests/module/lifecycle/approval/repository tests/module/lifecycle/exception -n 2` fails only because the pinned modules and SELifecycleDogfoodingOff do not exist yet (ImportError), with the previous tests of test_lifecycle_errors.py unchanged.

**Brief:**

Write the tests of the approval of a write and of the engine's own repository refusal. Specs: BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).

- test_approval.py, class TestWriteApproval:
  - confirm with assume_yes gives ConfirmAnswer.YES and asks nothing.
  - With no terminal and no assume_yes it gives ConfirmAnswer.UNATTENDED.
  - With a terminal, a typed answer gives YES or NO. Reuse the console helpers of tests/module/lifecycle/ (tty.py, echo.py) the way the upgrade tests do.
  - settle prints the UNATTENDED line naming `hscaffold upgrade --yes` and returns ExitCode.FAILURE; NO prints "Nothing written." and returns SUCCESS; YES returns None.
- repository/test_repository.py, class TestOwnRepositoryGuard. Build real folders in tmp_path, and real Git repositories with `git init` and `git remote add origin <url>` through subprocess (no mocks):
  - A folder with no pyproject.toml, or one named acme-api, is not own.
  - pyproject.toml named harness-scaffold with no Git, or with an origin ending in /harness-scaffold.git, is own.
  - The same name with origin git@host:someone/other-project.git is not own.
  - dogfooding_on is False with no harness.yaml, with an unparsable one or with `dogfooding: false`/`"yes"`, and True with `dogfooding: true`.
  - check raises SELifecycleDogfoodingOff on an own folder with dogfooding off, and its cause holds the root, "harness-scaffold" and "dogfooding". It returns None on another project and on an own folder with dogfooding on.
- tests/module/lifecycle/exception/test_lifecycle_errors.py: extend the existing class with SELifecycleDogfoodingOff (a subclass of SELifecycleError, EXIT_CODE ExitCode.FAILURE, exported by hscaffold.module.lifecycle.exception). Keep every existing test.

AGENT.md test rules: one Test class per file, sentence names, asyncio.run for coroutines, no unittest.mock.

Interface (the tests and the code meet on it): Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):
- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, "harness-scaffold" and "dogfooding". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.

hscaffold.module.lifecycle.approval.approval
- class WriteApproval
  - YES_OPTION: ClassVar[str] = "--yes"
  - UNATTENDED: ClassVar[str] = "Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes."
  - DECLINED: ClassVar[str] = "Nothing written."
  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)
  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.
  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:
    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.
    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.
    - YES prints nothing and returns None.
  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)

hscaffold.module.lifecycle.approval.repository.repository
- class OwnRepositoryGuard
  - PROJECT_NAME: ClassVar[str] = "harness-scaffold"
  - PROJECT_FILE: ClassVar[str] = "pyproject.toml"
  - CONFIG_FILE: ClassVar[str] = "harness.yaml"
  - DOGFOODING_KEY: ClassVar[str] = "dogfooding"
  - REMOTE: ClassVar[str] = "origin"
  - GIT_TIMEOUT_S: ClassVar[int] = 10
  - def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None (attributes executable, logger)
  - def is_own(self, root: Path) -> bool:
    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.
    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, ["remote", "get-url", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.
    - Exit 0 gives True only when the URL's last segment (split on "/" and ":"), without ".git" and in lower case, is PROJECT_NAME.
    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.
    - The URL is never logged.
  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level "dogfooding" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.
  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.

### <a id="k03"></a>K03: Tests of ChangeSetApproval: one previewed change set for a new rule or a new pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/approval/change/helpers.py`
- `tests/module/lifecycle/approval/change/test_rule.py`
- `tests/module/lifecycle/approval/change/test_pack.py`
- `tests/module/lifecycle/approval/change/test_refusal.py`

**Done when:** `uv run ruff check` on the four files passes, and `uv run pytest tests/module/lifecycle/approval/change -n 2` fails only because the pinned modules do not exist yet (ImportError).

**Brief:**

Write the tests of the change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md). It must be shown as the preview of REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) and written only with the person's approval (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), never in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md). See also D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md and UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md.

TICKET.md acceptance criterion 6: one change set lists each file and what calls for it, shown as one preview, and the files written are the files listed once confirmed.

- helpers.py: functions that build a RequiredChangeSet for a new rule (a hook file under .claude/ plus a Git hook under .githooks/, caller_kind rule) and one for a new pack (a CI job under .github/workflows/, caller_kind pack). Also a function that lists the files of a tree, with their bytes.
- test_rule.py, class TestChangeSetForARule, and test_pack.py, class TestChangeSetForAPack. Each must show:
  - preview lists every file with ADDED/CHANGED/UNCHANGED and a reason naming the summary and the caller.
  - Confirmed (assume_yes, and a typed yes with a terminal): the tree written equals the files of the preview, with the same content, each with its manifest entry, and nothing else changed in the project root.
  - Declined (typed no): nothing written, exit 0.
  - No terminal and no assume_yes: nothing written, the line names `hscaffold <command> --yes`, exit 1.
  - dry_run: preview printed, nothing written, exit 0.
  - A second apply of the same set reports nothing to write.
- test_refusal.py, class TestChangeSetRefusal:
  - In a tmp project whose pyproject.toml is named harness-scaffold and that has no Git, apply raises SELifecycleDogfoodingOff and writes nothing.
  - A project named acme-api is not affected.

Use real temporary folders and the console helpers of tests/module/lifecycle/ (tty.py, echo.py). AGENT.md test rules: one Test class per file, no unittest.mock, asyncio.run for coroutines.

Interface (the tests and the code meet on it): Models (hscaffold.model.module.lifecycle.approval):
- change.enums: @unique class ChangeCaller(StrEnum): PACK = "pack", RULE = "rule".
- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:
  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.
  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).
- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:
  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)
  - @property paths -> List[str], sorted.

hscaffold.module.lifecycle.approval.approval.WriteApproval:
- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)
- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., "--yes", default=False).ask(), UNATTENDED with no terminal.
- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:
  - UNATTENDED prints "Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes." and returns ExitCode.FAILURE.
  - NO prints "Nothing written." and returns ExitCode.SUCCESS.
  - YES gives None.

hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:
- __init__(executable: str = "git", logger: Optional[Logger] = None)
- is_own(root: Path) -> bool: pyproject.toml [project] name "harness-scaffold", and the origin remote's repository name "harness-scaffold" or no origin.
- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.
- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.

hscaffold.module.lifecycle.approval.change.change
- class ChangeSetApproval
  - WRITE_QUESTION: ClassVar[str] = "Write the change set?"
  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.
  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:
    - ChangeKind.ADDED when root/path is absent
    - CHANGED when its bytes differ from content encoded in UTF-8
    - UNCHANGED when they are equal
    - reason f"{summary} ({caller_kind.value} {caller})".
  - def apply(self, changes: RequiredChangeSet) -> ExitCode:
    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.
    2. preview = self.preview(changes), then self.screen.display(preview).
    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.
    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.
    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode("utf-8")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f"Written: {count} files. Manifest updated." and returns ExitCode.SUCCESS.
    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.

### <a id="k04"></a>K04: Tests of the dogfooding refusal in upgrade and uninstall

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/upgrade/test_dogfooding.py`
- `tests/module/lifecycle/uninstall/test_dogfooding.py`

**Done when:** `uv run ruff check` on the two files passes, and `uv run pytest tests/module/lifecycle/upgrade/test_dogfooding.py tests/module/lifecycle/uninstall/test_dogfooding.py -n 2` fails only because SELifecycleDogfoodingOff and the refusal do not exist yet.

**Brief:**

Write the tests of BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) in the lifecycle flows of UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). Also apply D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). TICKET.md acceptance criteria 4, 5 and 7.

- upgrade/test_dogfooding.py, class TestUpgradeDogfooding. The project root is a tmp folder whose pyproject.toml is named harness-scaffold and that has no Git, built with ScopeRoots(project=..., home=...) as the helpers of tests/module/lifecycle/upgrade/upgrade/ do.
  - Upgrade(...).upgrade() raises SELifecycleDogfoodingOff (EXIT_CODE ExitCode.FAILURE, cause naming the root, harness-scaffold and dogfooding), even with no harness.yaml, with --yes and with dry_run, and no file is written in the project root.
  - With scope AiToolScope.GLOBAL it is not refused for that reason.
  - A project named acme-api with a valid harness.yaml upgrades as before.
- uninstall/test_dogfooding.py, class TestUninstallDogfooding:
  - Uninstall with scope PROJECT in the same own root raises SELifecycleDogfoodingOff and removes nothing.
  - A project named acme-api is not affected.

Do not test the dogfooding-on path through Upgrade: HarnessConfig, held by another ticket, does not take the dogfooding key yet. That path is tested on OwnRepositoryGuard. The existing tests of tests/module/lifecycle/ must keep passing unchanged (criterion 7). AGENT.md test rules: one Test class per file, real folders, no unittest.mock.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)
- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.
- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.
- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.

hscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)
- New attribute guard (OwnRepositoryGuard()).
- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.

Used:
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard
  - __init__(executable: str = "git", logger: Optional[Logger] = None)
  - is_own(root: Path) -> bool: pyproject.toml [project] name "harness-scaffold", and the origin remote's repository name "harness-scaffold" or no origin.
  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.
  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.
- hscaffold.module.lifecycle.approval.approval.WriteApproval
  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)
  - confirm(question: str) -> ConfirmAnswer
  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]
- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, "harness-scaffold" and "dogfooding".

### <a id="k05"></a>K05: Tests of the guard-confirm hook name and its event

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/model/module/rule/hook/test_enums.py`
- `tests/model/module/rule/hook/event/test_event.py`

**Done when:** `uv run ruff check` on the two files passes, and `uv run pytest tests/model/module/rule/hook -n 2` fails only on the missing HookName.GUARD_CONFIRM and its kind.

**Brief:**

Extend the model tests of the hook catalogue with guard-confirm, the hook of REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) that is listed in the catalogue of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

- test_enums.py: HookName holds GUARD_CONFIRM = "guard-confirm", and the catalogue has seven names.
- event/test_event.py:
  - HookEvent accepts name "guard-confirm", and its kind is HookKind.BEFORE_SHELL.
  - An unknown name is refused with SEHookEventInvalidName whose action lists the seven names.

Keep every existing test and update only what pins six names. AGENT.md test rules apply.

Interface (the tests and the code meet on it): hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = "guard-confirm", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads "Guards an agent's --yes on a command of hscaffold." The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.

hscaffold.model.module.rule.hook.event.event.HookEvent:
- validate_name accepts "guard-confirm". For an unknown name it raises SEHookEventInvalidName(f"Invalid name: {value!r}.", "Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.").
- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.

### <a id="k06"></a>K06: Tests of the guard-confirm hook and of the seven-hook catalogue in HookFlow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/confirm/test_confirm.py`
- `tests/module/rule/hook/test_flow.py`
- `tests/module/rule/hook/test_event.py`
- `tests/command/rule/test_hook.py`

**Done when:** `uv run ruff check` on the four files passes, and `uv run pytest tests/module/rule/hook tests/command/rule/test_hook.py -n 2` fails only because GuardConfirmHook, HookName.GUARD_CONFIRM and the seventh default hook do not exist yet.

**Brief:**

Write the tests of the hook that refuses an agent's --yes on any command of hscaffold. Specs: REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md). TICKET.md acceptance criterion 1.

- guard/confirm/test_confirm.py, class TestGuardConfirmHook. Run decide with asyncio.run on real HookEvent objects (name guard-confirm, tool claude-code, cwd a tmp folder).
  - Refused, with the three messages "Refused: ...", "Rule: BR-F3-08 and REQ-T08-07..." and "Allowed: ...", for: `hscaffold upgrade --yes`, `hscaffold uninstall --scope project --yes`, `hscaffold rule add x --yes=true`, `uv run hscaffold upgrade -y`, `python -m hscaffold upgrade --yes`, `/usr/local/bin/hscaffold upgrade --yes`, `cd x && hscaffold upgrade --yes`, and `bash -c "hscaffold upgrade --yes"`.
  - The refusal is logged at INFO (caplog) without the command text.
  - Allowed with no message: `hscaffold upgrade`, `hscaffold upgrade --dry-run`, `git commit --yes`, `ls`, and an event with no command.
  - An unreadable command (an unbalanced quote) is refused.
  - NAME is HookName.GUARD_CONFIRM, MODULE is "tickets" and FAILS_CLOSED is True.
- test_flow.py: update the tests that pin the six default hooks. HookFlow().names() lists seven names with guard-confirm. `--list` prints a guard-confirm line with its module tickets. Running guard-confirm through HookFlow.answer with a Claude Code event for `hscaffold upgrade --yes` exits with ExitCode.USAGE and writes the refusal on stderr.
- test_event.py and tests/command/rule/test_hook.py: update only what pins the six names or the list output. Keep every other test.

AGENT.md test rules: one Test class per file, asyncio.run, no unittest.mock.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent(name="guard-confirm", ...).kind is HookKind.BEFORE_SHELL.

hscaffold.module.rule.hook.guard.confirm.confirm
- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard
  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM
  - MODULE: ClassVar[str] = "tickets"
  - RULE: ClassVar[str] = "BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person."
  - ALLOWED: ClassVar[str] = "Run the command without --yes, show the person its preview and let the person confirm."
  - PROGRAM: ClassVar[str] = "hscaffold"
  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({"--yes", "-y"})
  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.
  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)
  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
    - event.command None: allowed with no message.
    - self.reader.commands(event.command) is None: refused through self._refusal("Refused: the command cannot be read.", self.RULE, self.ALLOWED).
    - In each simple command, find the first word whose base name (path dropped, "\\" read as "/", lower case, ".exe" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with "--yes=", is refused through self._refusal("Refused: an agent passed --yes to hscaffold, which confirms a write for the person.", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, "Rule: " + RULE, "Allowed: " + ALLOWED]) and logs the refusal at INFO.
    - Otherwise allowed with no message (self._allowed()).
    - The command text is never logged.

hscaffold.module.rule.hook.flow.HookFlow:
- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().
- names() returns the seven sorted names.
- answer("guard-confirm", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.

### <a id="k07"></a>K07: Tests of the hook contract and the base mapping for guard-confirm

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/contract/hook/contract.py`
- `tests/contract/hook/recording/claude-code.json`
- `tests/contract/hook/recording/codex.json`
- `tests/contract/hook/recording/cursor.json`
- `tests/contract/hook/recording/gemini.json`
- `tests/extension/adapter/ai/hook/stand_in_mapping.py`
- `tests/extension/adapter/ai/hook/test_mapping.py`

**Done when:** `uv run ruff check` on the Python files passes, the JSON files parse, and `uv run pytest tests/contract/hook tests/extension/adapter/ai/hook -n 2` fails only because guard-confirm is not in HookName and not wired yet.

**Brief:**

Extend the hook contract so that every AI tool wires guard-confirm, the catalogue hook of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) that REQ-T08-07 requires (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md: a stand-in agent runs each command with --yes through its tool's guard). It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

- contract.py:
  - Add HookName.GUARD_CONFIRM to GUARDS.
  - Add EXPECTED[HookName.GUARD_CONFIRM] = ("hscaffold upgrade --yes", []).
  - Keep every check as it is, so the recordings, events, answers and templates of each tool are checked for guard-confirm too.
- recording/&lt;tool>.json:
  - Add a "guard-confirm" event in each tool's own shape. Copy that tool's "guard-git" event with the command "hscaffold upgrade --yes".
- stand_in_mapping.py:
  - Wire or lack GUARD_CONFIRM the way it treats GUARD_GIT, so that hook_events() covers the seven names.
- test_mapping.py:
  - read_event for guard-confirm with no command raises SEAdapterHookEventUnreadable when SHELL_EVENTS_ONLY is True, as for guard-git.
  - hook_events() of each shipped mapping holds guard-confirm with the pinned event and matcher.
  - Update what pins six names.

AGENT.md test rules apply.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE "tickets", fails closed) refuses `hscaffold ... --yes`.

Every hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:
- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", "Bash")  (hscaffold.extension.adapter.ai.claude.hook.mapping)
- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)
- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("beforeShellExecution", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)
- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("BeforeTool", "run_shell_command")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)

hscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable ("The event the tool sent has no command.").

hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains "guard-confirm": "PreToolUse".

Templates in src/hscaffold/conf/templates/adapter/ai/:
- claude/settings.json: the PreToolUse entry with matcher "Bash" holds, after guard-git, {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10}.
- claude/ci/settings.json is unchanged.
- codex/hooks.json: PreToolUse gains {"command": "hscaffold hook guard-confirm --tool codex"}.
- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": true}.
- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {"type": "command", "command": "hscaffold hook guard-confirm --tool gemini"}.

### <a id="k08"></a>K08: Tests of each adapter's templates for guard-confirm

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/claude/settings/test_settings.py`
- `tests/extension/adapter/ai/claude/claude/settings/test_lifecycle.py`
- `tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py`
- `tests/extension/adapter/ai/claude/claude/test_files.py`
- `tests/extension/adapter/ai/claude/claude/test_scopes.py`
- `tests/extension/adapter/ai/codex/test_files.py`
- `tests/extension/adapter/ai/cursor/templates/test_rendering.py`
- `tests/extension/adapter/ai/gemini/templates/test_catalog.py`

**Done when:** `uv run ruff check` on the eight files passes, and `uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/gemini -n 2` fails only on the guard-confirm assertions.

**Brief:**

Update the template tests of the four AI tool adapters so that each tool's settings call guard-confirm before a shell command, as REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) require.

REQ-T13-01's measure is six local hooks in Claude Code's project settings plus guard-role in its CI settings. REQ-T08-07 criterion 6: an upgrade only adds a refusal for an agent. D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md.

- In each listed file, change only the assertions that pin the hooks a template calls or the events of ClaudeCodeAdapter.HOOK_EVENTS.
- Add one test per tool that its rendered settings call guard-confirm at the pinned event and matcher.
- For Claude Code, check that settings_problems flags settings without guard-confirm, and that the CI settings stay without it.
- Keep every other test unchanged.

AGENT.md test rules apply.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE "tickets", fails closed) refuses `hscaffold ... --yes`.

Every hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:
- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", "Bash")  (hscaffold.extension.adapter.ai.claude.hook.mapping)
- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)
- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("beforeShellExecution", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)
- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("BeforeTool", "run_shell_command")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)

hscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable ("The event the tool sent has no command.").

hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains "guard-confirm": "PreToolUse".

Templates in src/hscaffold/conf/templates/adapter/ai/:
- claude/settings.json: the PreToolUse entry with matcher "Bash" holds, after guard-git, {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10}.
- claude/ci/settings.json is unchanged.
- codex/hooks.json: PreToolUse gains {"command": "hscaffold hook guard-confirm --tool codex"}.
- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": true}.
- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {"type": "command", "command": "hscaffold hook guard-confirm --tool gemini"}.

### <a id="k09"></a>K09: Change-set models: RequiredChange, RequiredChangeSet, ChangeCaller

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/approval/__init__.py`
- `src/hscaffold/model/module/lifecycle/approval/change/__init__.py`
- `src/hscaffold/model/module/lifecycle/approval/change/change.py`
- `src/hscaffold/model/module/lifecycle/approval/change/enums.py`
- `src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py`
- `src/hscaffold/model/module/lifecycle/approval/change/set/__init__.py`
- `src/hscaffold/model/module/lifecycle/approval/change/set/set.py`
- `src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py`

**Done when:** `uv run pytest tests/model/module/lifecycle/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/lifecycle/approval` is clean.

**Brief:**

Create the Pydantic models of one change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md, BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). Place them in model/module/lifecycle/approval/ as the repository layout says (docs/specs/03-technical/repository-layout.md).

Follow AGENT.md's model rules (D37):
- Field(description=...) on every field.
- A validate_&lt;field> (mode="before") on each field that raises its own SE exception, with no @classmethod.
- extra="forbid", frozen, validate_default.
- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.
- Google docstrings with Attributes: listing every field and constant, and messages written "Invalid &lt;field>: {value!r}." then "Must be ...".
- The exceptions are grouped in their files and re-exported in a sorted __all__.

Make the tests of K01 pass without changing them.

Interface (the tests and the code meet on it): Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.

hscaffold.model.module.lifecycle.approval.change.enums
- @unique class ChangeCaller(StrEnum): PACK = "pack", RULE = "rule" (what calls for a change).

hscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)
- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception
- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)
- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)
- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)
Each is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.

hscaffold.model.module.lifecycle.approval.change.change
- class RequiredChange(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root
  - content: str: the full text to write
  - summary: str: what the file adds or changes
  - caller: str: the id of the rule or the pack that calls for it
  - caller_kind: ChangeCaller
  - No field has a default.
  - validate_file (mode="before"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.
  - validate_content (mode="before"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.
  - validate_summary / validate_caller (mode="before"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.
  - validate_caller_kind (mode="before"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.
  - @model_validator(mode="after") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.

hscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)
- class SEInvalidRequiredChangeSetException(SEInvalidModelException)
- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)
- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)

hscaffold.model.module.lifecycle.approval.change.set.set
- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)
  - changes: List[RequiredChange]: at least one, kept in the order given
  - validate_changes (mode="before"): a non-empty list, else SERequiredChangeSetInvalidChanges
  - @model_validator(mode="after") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath
  - @property paths -> List[str]: the file paths, sorted

### <a id="k10"></a>K10: WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/approval/__init__.py`
- `src/hscaffold/module/lifecycle/approval/approval.py`
- `src/hscaffold/module/lifecycle/approval/repository/__init__.py`
- `src/hscaffold/module/lifecycle/approval/repository/repository.py`
- `src/hscaffold/module/lifecycle/exception/__init__.py`
- `src/hscaffold/module/lifecycle/exception/lifecycle_errors.py`

**Done when:** `uv run pytest tests/module/lifecycle/approval/test_approval.py tests/module/lifecycle/approval/repository tests/module/lifecycle/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle` is clean.

**Brief:**

Build the approval of a write and the engine's refusal of its own repository in src/hscaffold/module/lifecycle/approval/. Specs:
- BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md (with --yes the write is made without a question, and with no terminal and no --yes nothing is written and the exit code is 1)
- BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md
- REQ-T07-06: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md
- D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md
- UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md

Add SELifecycleDogfoodingOff to the lifecycle error family and re-export it. The key dogfooding is read from the raw harness.yaml, since HarnessConfig is held by another ticket (T3.37): do not touch src/hscaffold/model/core/config/.

Run Git only through GitCommandFactory, never subprocess (the runnable-factory and process-runnable rules). Follow AGENT.md:
- loggers stored by the class, never passed
- lazy logs, at ERROR before each raise
- messages one sentence per line with no semicolons
- the two banners, async methods after the sync ones
- typing from typing, never Any or object
- Google docstrings in British English

Never log the remote URL or the file contents. Make the tests of K02 pass without changing them.

Interface (the tests and the code meet on it): Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):
- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, "harness-scaffold" and "dogfooding". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.

hscaffold.module.lifecycle.approval.approval
- class WriteApproval
  - YES_OPTION: ClassVar[str] = "--yes"
  - UNATTENDED: ClassVar[str] = "Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes."
  - DECLINED: ClassVar[str] = "Nothing written."
  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)
  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.
  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:
    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.
    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.
    - YES prints nothing and returns None.
  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)

hscaffold.module.lifecycle.approval.repository.repository
- class OwnRepositoryGuard
  - PROJECT_NAME: ClassVar[str] = "harness-scaffold"
  - PROJECT_FILE: ClassVar[str] = "pyproject.toml"
  - CONFIG_FILE: ClassVar[str] = "harness.yaml"
  - DOGFOODING_KEY: ClassVar[str] = "dogfooding"
  - REMOTE: ClassVar[str] = "origin"
  - GIT_TIMEOUT_S: ClassVar[int] = 10
  - def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None (attributes executable, logger)
  - def is_own(self, root: Path) -> bool:
    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.
    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, ["remote", "get-url", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.
    - Exit 0 gives True only when the URL's last segment (split on "/" and ":"), without ".git" and in lower case, is PROJECT_NAME.
    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.
    - The URL is never logged.
  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level "dogfooding" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.
  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.

### <a id="k13"></a>K13: HookName.GUARD_CONFIRM and its HookEvent kind

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/rule/hook/enums.py`
- `src/hscaffold/model/module/rule/hook/event/event.py`

**Done when:** `uv run pytest tests/model/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/hook` is clean.

**Brief:**

Add guard-confirm to the hook catalogue's model, as REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) state. It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

- Keep the members sorted and listed under Attributes:.
- Keep the model free of logging.

Adding the member makes every HookMapping.hook_events() refuse until the adapters wire it: that is done by K15 and K16, so do not touch extension/ here.

Make the tests of K05 pass without changing them.

Interface (the tests and the code meet on it): hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = "guard-confirm", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads "Guards an agent's --yes on a command of hscaffold." The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.

hscaffold.model.module.rule.hook.event.event.HookEvent:
- validate_name accepts "guard-confirm". For an unknown name it raises SEHookEventInvalidName(f"Invalid name: {value!r}.", "Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.").
- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.

### <a id="k11"></a>K11: ChangeSetApproval: preview, confirm and write one change set

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/approval/change/__init__.py`
- `src/hscaffold/module/lifecycle/approval/change/change.py`

**Done when:** `uv run pytest tests/module/lifecycle/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle/approval` is clean.

**Brief:**

Build ChangeSetApproval in src/hscaffold/module/lifecycle/approval/change/. It shows the change set a new rule or a new pack calls for as one preview (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, through UpgradePreview as REQ-T07-06 says: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).

- It writes exactly the files listed, each a managed file with its manifest entry (Generation), and only once the person confirms (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md, through WriteApproval).
- It writes nothing in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md, through OwnRepositoryGuard).
- Also apply D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).

Follow AGENT.md:
- loggers not passed
- lazy logs, at ERROR before a raise
- no file content logged
- banners, async after sync
- Google docstrings

Make the tests of K03 pass without changing them.

Interface (the tests and the code meet on it): Models (hscaffold.model.module.lifecycle.approval):
- change.enums: @unique class ChangeCaller(StrEnum): PACK = "pack", RULE = "rule".
- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:
  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (".claude/", ".github/", ".githooks/", ".husky/", ".git/hooks/")
  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.
  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).
- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:
  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)
  - @property paths -> List[str], sorted.

hscaffold.module.lifecycle.approval.approval.WriteApproval:
- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)
- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., "--yes", default=False).ask(), UNATTENDED with no terminal.
- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:
  - UNATTENDED prints "Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes." and returns ExitCode.FAILURE.
  - NO prints "Nothing written." and returns ExitCode.SUCCESS.
  - YES gives None.

hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:
- __init__(executable: str = "git", logger: Optional[Logger] = None)
- is_own(root: Path) -> bool: pyproject.toml [project] name "harness-scaffold", and the origin remote's repository name "harness-scaffold" or no origin.
- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.
- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.

hscaffold.module.lifecycle.approval.change.change
- class ChangeSetApproval
  - WRITE_QUESTION: ClassVar[str] = "Write the change set?"
  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.
  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:
    - ChangeKind.ADDED when root/path is absent
    - CHANGED when its bytes differ from content encoded in UTF-8
    - UNCHANGED when they are equal
    - reason f"{summary} ({caller_kind.value} {caller})".
  - def apply(self, changes: RequiredChangeSet) -> ExitCode:
    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.
    2. preview = self.preview(changes), then self.screen.display(preview).
    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.
    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.
    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode("utf-8")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f"Written: {count} files. Manifest updated." and returns ExitCode.SUCCESS.
    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.

### <a id="k12"></a>K12: Upgrade and uninstall refuse the engine's own repository, and Upgrade confirms through WriteApproval

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`
- `src/hscaffold/module/lifecycle/uninstall/uninstall.py`

**Done when:** `uv run pytest tests/module/lifecycle -n 2`, `uv run pytest tests/command -n 2 -k "upgrade or uninstall"` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle` is clean.

**Brief:**

Wire the approval module into the lifecycle flows of UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).

- Upgrade and Uninstall refuse to upgrade or remove managed files in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md).
- Upgrade takes its write confirmation from WriteApproval (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md, REQ-T07-06: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md).

The built behaviour must not change otherwise (D47 and TICKET.md criteria 2, 3, 5 and 7): every existing test of tests/module/lifecycle/ and tests/command/lifecycle/ passes unchanged.

Follow AGENT.md:
- no logger passed to the new classes
- update the Attributes: and Raises: sections
- banners, async after sync

Make the tests of K04 pass without changing them.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)
- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.
- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.
- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.

hscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)
- New attribute guard (OwnRepositoryGuard()).
- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.

Used:
- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard
  - __init__(executable: str = "git", logger: Optional[Logger] = None)
  - is_own(root: Path) -> bool: pyproject.toml [project] name "harness-scaffold", and the origin remote's repository name "harness-scaffold" or no origin.
  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.
  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.
- hscaffold.module.lifecycle.approval.approval.WriteApproval
  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)
  - confirm(question: str) -> ConfirmAnswer
  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]
- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, "harness-scaffold" and "dogfooding".

### <a id="k14"></a>K14: GuardConfirmHook and the seventh hook of HookFlow

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K13](#k13) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/confirm/__init__.py`
- `src/hscaffold/module/rule/hook/guard/confirm/confirm.py`
- `src/hscaffold/module/rule/hook/flow.py`

**Done when:** `uv run pytest tests/module/rule/hook tests/command/rule/test_hook.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/hook` is clean.

**Brief:**

Build the hook that refuses an agent's --yes on any command of hscaffold, in src/hscaffold/module/rule/hook/guard/confirm/. Specs:
- REQ-T08-07: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md
- BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md
- D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md
- UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (module Tickets)

Add it to HookFlow's default hooks.

- Model it on GuardGitHook (module/rule/hook/guard/git/git.py): reuse ShellCommandReader and GuardHook._refusal/_allowed.
- Start no process, and never log or repeat the command text.

Follow AGENT.md:
- the logger stored by the class
- match/case where it branches on an enum
- banners, async after sync
- Google docstrings, with "seven" in HookFlow's docstrings

Make the tests of K06 pass without changing them.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent(name="guard-confirm", ...).kind is HookKind.BEFORE_SHELL.

hscaffold.module.rule.hook.guard.confirm.confirm
- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard
  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM
  - MODULE: ClassVar[str] = "tickets"
  - RULE: ClassVar[str] = "BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person."
  - ALLOWED: ClassVar[str] = "Run the command without --yes, show the person its preview and let the person confirm."
  - PROGRAM: ClassVar[str] = "hscaffold"
  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({"--yes", "-y"})
  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.
  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)
  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
    - event.command None: allowed with no message.
    - self.reader.commands(event.command) is None: refused through self._refusal("Refused: the command cannot be read.", self.RULE, self.ALLOWED).
    - In each simple command, find the first word whose base name (path dropped, "\\" read as "/", lower case, ".exe" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with "--yes=", is refused through self._refusal("Refused: an agent passed --yes to hscaffold, which confirms a write for the person.", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, "Rule: " + RULE, "Allowed: " + ALLOWED]) and logs the refusal at INFO.
    - Otherwise allowed with no message (self._allowed()).
    - The command text is never logged.

hscaffold.module.rule.hook.flow.HookFlow:
- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().
- names() returns the seven sorted names.
- answer("guard-confirm", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.

### <a id="k15"></a>K15: Wire guard-confirm in the base mapping and in Claude Code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K08](#k08), [K13](#k13) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/hook.py`
- `src/hscaffold/extension/adapter/ai/claude/hook/mapping.py`
- `src/hscaffold/extension/adapter/ai/claude/claude.py`
- `src/hscaffold/conf/templates/adapter/ai/claude/settings.json`

**Done when:** `uv run pytest tests/extension/adapter/ai/hook tests/extension/adapter/ai/claude -n 2`, `uv run pytest tests/contract/hook -n 2 -k claude` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/extension/adapter/ai` is clean.

**Brief:**

Wire guard-confirm for Claude Code, at the PreToolUse event on Bash like guard-git. That gives six local hooks in the project settings and guard-role in the CI settings, as REQ-T13-01 measures (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). REQ-T08-07 requires it (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md: an upgrade only adds a refusal for an agent). See also D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

- Make HookMapping.read_event treat GUARD_CONFIRM like GUARD_GIT.
- Add the wiring to ClaudeCodeHookMapping and "guard-confirm" to ClaudeCodeAdapter.HOOK_EVENTS.
- Add the hook to the Bash entry of the settings.json template. Leave claude/ci/settings.json unchanged.
- Update the Attributes:/Notes: of the classes you change.

Make the Claude Code parts of the tests of K07 and K08 pass without changing them. The contract tests of Codex, Cursor and Gemini CLI pass once K16 lands.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE "tickets", fails closed) refuses `hscaffold ... --yes`.

Every hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:
- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", "Bash")  (hscaffold.extension.adapter.ai.claude.hook.mapping)
- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)
- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("beforeShellExecution", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)
- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("BeforeTool", "run_shell_command")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)

hscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable ("The event the tool sent has no command.").

hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains "guard-confirm": "PreToolUse".

Templates in src/hscaffold/conf/templates/adapter/ai/:
- claude/settings.json: the PreToolUse entry with matcher "Bash" holds, after guard-git, {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10}.
- claude/ci/settings.json is unchanged.
- codex/hooks.json: PreToolUse gains {"command": "hscaffold hook guard-confirm --tool codex"}.
- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": true}.
- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {"type": "command", "command": "hscaffold hook guard-confirm --tool gemini"}.

### <a id="k16"></a>K16: Wire guard-confirm in Codex, Cursor and Gemini CLI

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K07](#k07), [K08](#k08), [K13](#k13) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/codex/hook/mapping.py`
- `src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py`
- `src/hscaffold/extension/adapter/ai/gemini/hook/mapping.py`
- `src/hscaffold/conf/templates/adapter/ai/codex/hooks.json`
- `src/hscaffold/conf/templates/adapter/ai/cursor/cursor/hooks.json`
- `src/hscaffold/conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json`
- `src/hscaffold/conf/templates/adapter/ai/gemini/settings.json`

**Done when:** `uv run pytest tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/gemini -n 2`, `uv run pytest tests/contract/hook -n 2` (once K15 has landed) and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/extension/adapter/ai` is clean.

**Brief:**

Wire guard-confirm for Codex, Cursor and Gemini CLI, each at the event and matcher of its guard-git. Specs: REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

- Add the WIRINGS entries, and update each mapping's docstring.
- Add the template entries pinned below, with Cursor's failing closed.

Make the Codex, Cursor and Gemini CLI parts of the tests of K07 and K08 pass without changing them.

Interface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = "guard-confirm". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE "tickets", fails closed) refuses `hscaffold ... --yes`.

Every hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:
- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", "Bash")  (hscaffold.extension.adapter.ai.claude.hook.mapping)
- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("PreToolUse", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)
- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("beforeShellExecution", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)
- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = ("BeforeTool", "run_shell_command")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)

hscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable ("The event the tool sent has no command.").

hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains "guard-confirm": "PreToolUse".

Templates in src/hscaffold/conf/templates/adapter/ai/:
- claude/settings.json: the PreToolUse entry with matcher "Bash" holds, after guard-git, {"type": "command", "command": "hscaffold hook guard-confirm", "timeout": 10}.
- claude/ci/settings.json is unchanged.
- codex/hooks.json: PreToolUse gains {"command": "hscaffold hook guard-confirm --tool codex"}.
- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {"command": "hscaffold hook guard-confirm --tool cursor", "failClosed": true}.
- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {"type": "command", "command": "hscaffold hook guard-confirm --tool gemini"}.

### <a id="k17"></a>K17: READMEs of module/lifecycle and model/module/lifecycle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/`
- `src/hscaffold/model/module/lifecycle/README.md`
- `src/hscaffold/model/module/lifecycle/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/lifecycle/ and src/hscaffold/model/module/lifecycle/ with the readme skill (.claude/skills/readme/) and TKT-29: the root README's header, the sections in order, prose on how it works, a Mermaid diagram and a fresh graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Describe what this ticket adds:
- the approval/ package: WriteApproval (--yes writes without a question, no terminal and no --yes writes nothing and exits 1), OwnRepositoryGuard (the engine's own repository refused unless dogfooding: true), and ChangeSetApproval (one previewed change set for a rule or a pack)
- the RequiredChange and RequiredChangeSet models
- the refusal in upgrade and uninstall

Link BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), REQ-T07-08 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), as relative links from each README.

Say that dogfooding is read from the raw harness.yaml and stays off until P5. British English, no em dash. Do not touch the container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md).

### <a id="k18"></a>K18: READMEs of module/rule and model/module/rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`
- `src/hscaffold/model/module/rule/README.md`
- `src/hscaffold/model/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.

**Brief:**

Update the READMEs of src/hscaffold/module/rule/ and src/hscaffold/model/module/rule/ with the readme skill (.claude/skills/readme/) and TKT-29: header, sections in order, prose, a Mermaid diagram and a graph redrawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

The catalogue now has seven hooks. Add guard-confirm to the hook table: module tickets, fails closed, refuses an agent's --yes (or -y, --yes=) on any command of hscaffold, naming BR-F3-08 and REQ-T08-07, in hook/guard/confirm/confirm.py. Add it to the examples of `hscaffold hook`, and add HookName.GUARD_CONFIRM with its kind before-shell.

Link REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), as relative links. Fix every "six hooks" sentence. British English, no em dash.

### <a id="k19"></a>K19: READMEs of the four AI tool adapters and of conf/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/claude/.graphify/`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/codex/.graphify/`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/.graphify/`
- `src/hscaffold/extension/adapter/ai/gemini/README.md`
- `src/hscaffold/extension/adapter/ai/gemini/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder` prints nothing for each of src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/gemini and src/hscaffold/conf.

**Brief:**

Update the READMEs of the Claude Code, Codex, Cursor and Gemini CLI adapters and of src/hscaffold/conf/ with the readme skill (.claude/skills/readme/) and TKT-29. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, or write `> No code graph: <why>` where the folder has no code.

In each hook table and template table, add guard-confirm at its event and matcher:
- Claude Code: PreToolUse on Bash, 10 s, in settings.json only, not the CI settings
- Codex: PreToolUse
- Cursor: beforeShellExecution, failClosed, in both cursor/hooks.json and grok/hooks/hscaffold.json
- Gemini CLI: BeforeTool on run_shell_command

Update the hook counts (Gemini CLI wires four of the seven, for example, and Claude Code six local plus guard-role in CI).

Link REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), as relative links. British English, no em dash. Leave the container README src/hscaffold/extension/adapter/ai/README.md to the integration.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the change-set models (RequiredChange, RequiredChangeSet, ChangeCaller)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/lifecycle/approval/change/test_change.py",
      "tests/model/module/lifecycle/approval/change/test_enums.py",
      "tests/model/module/lifecycle/approval/change/set/test_set.py"
    ],
    "brief": "Write the tests of the models that hold one change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md, BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). The models do not exist yet: test the pinned interface exactly.\n\n- test_change.py: one class TestRequiredChange with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Since no field has a default, test_defaults and test_none_becomes_the_default check that a missing or None field is refused. Also test that a path outside .claude/, .github/, .githooks/, .husky/ or .git/hooks/ (for example src/app.py or harness.yaml) raises SERequiredChangeOutsideHarness, and that each allowed folder passes. Use pytest.mark.parametrize for the bad values, each with its specific SE exception.\n- test_enums.py: one class TestEnums for ChangeCaller (values pack and rule, kebab-case, @unique).\n- set/test_set.py: one class TestRequiredChangeSet with the six model tests, plus: an empty list is refused, two changes with the same path raise SERequiredChangeSetDuplicatePath, and paths gives the sorted paths.\n\nBuild the ManagedFile with real values (for example path .claude/settings.json, tool claude-code, a valid ManagedFileKind, template claude/settings.json). AGENT.md test rules apply: no __init__.py, one Test class per file, sentence-style names, no unittest.mock, the specific exception in pytest.raises.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.\n\nhscaffold.model.module.lifecycle.approval.change.enums\n- @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\" (what calls for a change).\n\nhscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)\n- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)\n- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)\nEach is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.\n\nhscaffold.model.module.lifecycle.approval.change.change\n- class RequiredChange(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root\n  - content: str: the full text to write\n  - summary: str: what the file adds or changes\n  - caller: str: the id of the rule or the pack that calls for it\n  - caller_kind: ChangeCaller\n  - No field has a default.\n  - validate_file (mode=\"before\"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.\n  - validate_content (mode=\"before\"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.\n  - validate_summary / validate_caller (mode=\"before\"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.\n  - validate_caller_kind (mode=\"before\"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.\n  - @model_validator(mode=\"after\") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.\n\nhscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)\n- class SEInvalidRequiredChangeSetException(SEInvalidModelException)\n- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)\n- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)\n\nhscaffold.model.module.lifecycle.approval.change.set.set\n- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - changes: List[RequiredChange]: at least one, kept in the order given\n  - validate_changes (mode=\"before\"): a non-empty list, else SERequiredChangeSetInvalidChanges\n  - @model_validator(mode=\"after\") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath\n  - @property paths -> List[str]: the file paths, sorted",
    "done_when": "`uv run ruff check` on the three files passes, and `uv run pytest tests/model/module/lifecycle/approval -n 2` fails only because hscaffold.model.module.lifecycle.approval does not exist yet (ImportError), not because of a syntax or fixture error.",
    "interface": "Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.\n\nhscaffold.model.module.lifecycle.approval.change.enums\n- @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\" (what calls for a change).\n\nhscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)\n- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)\n- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)\nEach is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.\n\nhscaffold.model.module.lifecycle.approval.change.change\n- class RequiredChange(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root\n  - content: str: the full text to write\n  - summary: str: what the file adds or changes\n  - caller: str: the id of the rule or the pack that calls for it\n  - caller_kind: ChangeCaller\n  - No field has a default.\n  - validate_file (mode=\"before\"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.\n  - validate_content (mode=\"before\"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.\n  - validate_summary / validate_caller (mode=\"before\"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.\n  - validate_caller_kind (mode=\"before\"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.\n  - @model_validator(mode=\"after\") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.\n\nhscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)\n- class SEInvalidRequiredChangeSetException(SEInvalidModelException)\n- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)\n- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)\n\nhscaffold.model.module.lifecycle.approval.change.set.set\n- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - changes: List[RequiredChange]: at least one, kept in the order given\n  - validate_changes (mode=\"before\"): a non-empty list, else SERequiredChangeSetInvalidChanges\n  - @model_validator(mode=\"after\") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath\n  - @property paths -> List[str]: the file paths, sorted",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/approval/test_approval.py",
      "tests/module/lifecycle/approval/repository/test_repository.py",
      "tests/module/lifecycle/exception/test_lifecycle_errors.py"
    ],
    "brief": "Write the tests of the approval of a write and of the engine's own repository refusal. Specs: BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n\n- test_approval.py, class TestWriteApproval:\n  - confirm with assume_yes gives ConfirmAnswer.YES and asks nothing.\n  - With no terminal and no assume_yes it gives ConfirmAnswer.UNATTENDED.\n  - With a terminal, a typed answer gives YES or NO. Reuse the console helpers of tests/module/lifecycle/ (tty.py, echo.py) the way the upgrade tests do.\n  - settle prints the UNATTENDED line naming `hscaffold upgrade --yes` and returns ExitCode.FAILURE; NO prints \"Nothing written.\" and returns SUCCESS; YES returns None.\n- repository/test_repository.py, class TestOwnRepositoryGuard. Build real folders in tmp_path, and real Git repositories with `git init` and `git remote add origin <url>` through subprocess (no mocks):\n  - A folder with no pyproject.toml, or one named acme-api, is not own.\n  - pyproject.toml named harness-scaffold with no Git, or with an origin ending in /harness-scaffold.git, is own.\n  - The same name with origin git@host:someone/other-project.git is not own.\n  - dogfooding_on is False with no harness.yaml, with an unparsable one or with `dogfooding: false`/`\"yes\"`, and True with `dogfooding: true`.\n  - check raises SELifecycleDogfoodingOff on an own folder with dogfooding off, and its cause holds the root, \"harness-scaffold\" and \"dogfooding\". It returns None on another project and on an own folder with dogfooding on.\n- tests/module/lifecycle/exception/test_lifecycle_errors.py: extend the existing class with SELifecycleDogfoodingOff (a subclass of SELifecycleError, EXIT_CODE ExitCode.FAILURE, exported by hscaffold.module.lifecycle.exception). Keep every existing test.\n\nAGENT.md test rules: one Test class per file, sentence names, asyncio.run for coroutines, no unittest.mock.\n\nInterface (the tests and the code meet on it): Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):\n- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, \"harness-scaffold\" and \"dogfooding\". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.\n\nhscaffold.module.lifecycle.approval.approval\n- class WriteApproval\n  - YES_OPTION: ClassVar[str] = \"--yes\"\n  - UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\"\n  - DECLINED: ClassVar[str] = \"Nothing written.\"\n  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)\n  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.\n  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.\n    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.\n    - YES prints nothing and returns None.\n  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)\n\nhscaffold.module.lifecycle.approval.repository.repository\n- class OwnRepositoryGuard\n  - PROJECT_NAME: ClassVar[str] = \"harness-scaffold\"\n  - PROJECT_FILE: ClassVar[str] = \"pyproject.toml\"\n  - CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  - DOGFOODING_KEY: ClassVar[str] = \"dogfooding\"\n  - REMOTE: ClassVar[str] = \"origin\"\n  - GIT_TIMEOUT_S: ClassVar[int] = 10\n  - def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None (attributes executable, logger)\n  - def is_own(self, root: Path) -> bool:\n    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.\n    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, [\"remote\", \"get-url\", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.\n    - Exit 0 gives True only when the URL's last segment (split on \"/\" and \":\"), without \".git\" and in lower case, is PROJECT_NAME.\n    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.\n    - The URL is never logged.\n  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level \"dogfooding\" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.\n  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.",
    "done_when": "`uv run ruff check` on the three files passes, and `uv run pytest tests/module/lifecycle/approval/test_approval.py tests/module/lifecycle/approval/repository tests/module/lifecycle/exception -n 2` fails only because the pinned modules and SELifecycleDogfoodingOff do not exist yet (ImportError), with the previous tests of test_lifecycle_errors.py unchanged.",
    "interface": "Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):\n- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, \"harness-scaffold\" and \"dogfooding\". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.\n\nhscaffold.module.lifecycle.approval.approval\n- class WriteApproval\n  - YES_OPTION: ClassVar[str] = \"--yes\"\n  - UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\"\n  - DECLINED: ClassVar[str] = \"Nothing written.\"\n  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)\n  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.\n  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.\n    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.\n    - YES prints nothing and returns None.\n  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)\n\nhscaffold.module.lifecycle.approval.repository.repository\n- class OwnRepositoryGuard\n  - PROJECT_NAME: ClassVar[str] = \"harness-scaffold\"\n  - PROJECT_FILE: ClassVar[str] = \"pyproject.toml\"\n  - CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  - DOGFOODING_KEY: ClassVar[str] = \"dogfooding\"\n  - REMOTE: ClassVar[str] = \"origin\"\n  - GIT_TIMEOUT_S: ClassVar[int] = 10\n  - def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None (attributes executable, logger)\n  - def is_own(self, root: Path) -> bool:\n    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.\n    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, [\"remote\", \"get-url\", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.\n    - Exit 0 gives True only when the URL's last segment (split on \"/\" and \":\"), without \".git\" and in lower case, is PROJECT_NAME.\n    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.\n    - The URL is never logged.\n  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level \"dogfooding\" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.\n  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of ChangeSetApproval: one previewed change set for a new rule or a new pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/approval/change/helpers.py",
      "tests/module/lifecycle/approval/change/test_rule.py",
      "tests/module/lifecycle/approval/change/test_pack.py",
      "tests/module/lifecycle/approval/change/test_refusal.py"
    ],
    "brief": "Write the tests of the change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md). It must be shown as the preview of REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md) and written only with the person's approval (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), never in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md). See also D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md and UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md.\n\nTICKET.md acceptance criterion 6: one change set lists each file and what calls for it, shown as one preview, and the files written are the files listed once confirmed.\n\n- helpers.py: functions that build a RequiredChangeSet for a new rule (a hook file under .claude/ plus a Git hook under .githooks/, caller_kind rule) and one for a new pack (a CI job under .github/workflows/, caller_kind pack). Also a function that lists the files of a tree, with their bytes.\n- test_rule.py, class TestChangeSetForARule, and test_pack.py, class TestChangeSetForAPack. Each must show:\n  - preview lists every file with ADDED/CHANGED/UNCHANGED and a reason naming the summary and the caller.\n  - Confirmed (assume_yes, and a typed yes with a terminal): the tree written equals the files of the preview, with the same content, each with its manifest entry, and nothing else changed in the project root.\n  - Declined (typed no): nothing written, exit 0.\n  - No terminal and no assume_yes: nothing written, the line names `hscaffold <command> --yes`, exit 1.\n  - dry_run: preview printed, nothing written, exit 0.\n  - A second apply of the same set reports nothing to write.\n- test_refusal.py, class TestChangeSetRefusal:\n  - In a tmp project whose pyproject.toml is named harness-scaffold and that has no Git, apply raises SELifecycleDogfoodingOff and writes nothing.\n  - A project named acme-api is not affected.\n\nUse real temporary folders and the console helpers of tests/module/lifecycle/ (tty.py, echo.py). AGENT.md test rules: one Test class per file, no unittest.mock, asyncio.run for coroutines.\n\nInterface (the tests and the code meet on it): Models (hscaffold.model.module.lifecycle.approval):\n- change.enums: @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\".\n- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.\n  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).\n- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:\n  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)\n  - @property paths -> List[str], sorted.\n\nhscaffold.module.lifecycle.approval.approval.WriteApproval:\n- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., \"--yes\", default=False).ask(), UNATTENDED with no terminal.\n- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n  - UNATTENDED prints \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\" and returns ExitCode.FAILURE.\n  - NO prints \"Nothing written.\" and returns ExitCode.SUCCESS.\n  - YES gives None.\n\nhscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:\n- __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n- is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.\n\nhscaffold.module.lifecycle.approval.change.change\n- class ChangeSetApproval\n  - WRITE_QUESTION: ClassVar[str] = \"Write the change set?\"\n  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.\n  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f\"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}\", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:\n    - ChangeKind.ADDED when root/path is absent\n    - CHANGED when its bytes differ from content encoded in UTF-8\n    - UNCHANGED when they are equal\n    - reason f\"{summary} ({caller_kind.value} {caller})\".\n  - def apply(self, changes: RequiredChangeSet) -> ExitCode:\n    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.\n    2. preview = self.preview(changes), then self.screen.display(preview).\n    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.\n    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.\n    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode(\"utf-8\")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f\"Written: {count} files. Manifest updated.\" and returns ExitCode.SUCCESS.\n    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.",
    "done_when": "`uv run ruff check` on the four files passes, and `uv run pytest tests/module/lifecycle/approval/change -n 2` fails only because the pinned modules do not exist yet (ImportError).",
    "interface": "Models (hscaffold.model.module.lifecycle.approval):\n- change.enums: @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\".\n- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.\n  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).\n- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:\n  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)\n  - @property paths -> List[str], sorted.\n\nhscaffold.module.lifecycle.approval.approval.WriteApproval:\n- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., \"--yes\", default=False).ask(), UNATTENDED with no terminal.\n- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n  - UNATTENDED prints \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\" and returns ExitCode.FAILURE.\n  - NO prints \"Nothing written.\" and returns ExitCode.SUCCESS.\n  - YES gives None.\n\nhscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:\n- __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n- is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.\n\nhscaffold.module.lifecycle.approval.change.change\n- class ChangeSetApproval\n  - WRITE_QUESTION: ClassVar[str] = \"Write the change set?\"\n  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.\n  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f\"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}\", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:\n    - ChangeKind.ADDED when root/path is absent\n    - CHANGED when its bytes differ from content encoded in UTF-8\n    - UNCHANGED when they are equal\n    - reason f\"{summary} ({caller_kind.value} {caller})\".\n  - def apply(self, changes: RequiredChangeSet) -> ExitCode:\n    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.\n    2. preview = self.preview(changes), then self.screen.display(preview).\n    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.\n    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.\n    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode(\"utf-8\")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f\"Written: {count} files. Manifest updated.\" and returns ExitCode.SUCCESS.\n    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the dogfooding refusal in upgrade and uninstall",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/upgrade/test_dogfooding.py",
      "tests/module/lifecycle/uninstall/test_dogfooding.py"
    ],
    "brief": "Write the tests of BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) in the lifecycle flows of UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md). Also apply D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). TICKET.md acceptance criteria 4, 5 and 7.\n\n- upgrade/test_dogfooding.py, class TestUpgradeDogfooding. The project root is a tmp folder whose pyproject.toml is named harness-scaffold and that has no Git, built with ScopeRoots(project=..., home=...) as the helpers of tests/module/lifecycle/upgrade/upgrade/ do.\n  - Upgrade(...).upgrade() raises SELifecycleDogfoodingOff (EXIT_CODE ExitCode.FAILURE, cause naming the root, harness-scaffold and dogfooding), even with no harness.yaml, with --yes and with dry_run, and no file is written in the project root.\n  - With scope AiToolScope.GLOBAL it is not refused for that reason.\n  - A project named acme-api with a valid harness.yaml upgrades as before.\n- uninstall/test_dogfooding.py, class TestUninstallDogfooding:\n  - Uninstall with scope PROJECT in the same own root raises SELifecycleDogfoodingOff and removes nothing.\n  - A project named acme-api is not affected.\n\nDo not test the dogfooding-on path through Upgrade: HarnessConfig, held by another ticket, does not take the dogfooding key yet. That path is tested on OwnRepositoryGuard. The existing tests of tests/module/lifecycle/ must keep passing unchanged (criterion 7). AGENT.md test rules: one Test class per file, real folders, no unittest.mock.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.\n- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.\n- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.\n\nhscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)\n- New attribute guard (OwnRepositoryGuard()).\n- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.\n\nUsed:\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard\n  - __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n  - is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.\n- hscaffold.module.lifecycle.approval.approval.WriteApproval\n  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n  - confirm(question: str) -> ConfirmAnswer\n  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]\n- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, \"harness-scaffold\" and \"dogfooding\".",
    "done_when": "`uv run ruff check` on the two files passes, and `uv run pytest tests/module/lifecycle/upgrade/test_dogfooding.py tests/module/lifecycle/uninstall/test_dogfooding.py -n 2` fails only because SELifecycleDogfoodingOff and the refusal do not exist yet.",
    "interface": "hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.\n- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.\n- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.\n\nhscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)\n- New attribute guard (OwnRepositoryGuard()).\n- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.\n\nUsed:\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard\n  - __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n  - is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.\n- hscaffold.module.lifecycle.approval.approval.WriteApproval\n  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n  - confirm(question: str) -> ConfirmAnswer\n  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]\n- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, \"harness-scaffold\" and \"dogfooding\".",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the guard-confirm hook name and its event",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/rule/hook/test_enums.py",
      "tests/model/module/rule/hook/event/test_event.py"
    ],
    "brief": "Extend the model tests of the hook catalogue with guard-confirm, the hook of REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) that is listed in the catalogue of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\n- test_enums.py: HookName holds GUARD_CONFIRM = \"guard-confirm\", and the catalogue has seven names.\n- event/test_event.py:\n  - HookEvent accepts name \"guard-confirm\", and its kind is HookKind.BEFORE_SHELL.\n  - An unknown name is refused with SEHookEventInvalidName whose action lists the seven names.\n\nKeep every existing test and update only what pins six names. AGENT.md test rules apply.\n\nInterface (the tests and the code meet on it): hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = \"guard-confirm\", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads \"Guards an agent's --yes on a command of hscaffold.\" The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.\n\nhscaffold.model.module.rule.hook.event.event.HookEvent:\n- validate_name accepts \"guard-confirm\". For an unknown name it raises SEHookEventInvalidName(f\"Invalid name: {value!r}.\", \"Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.\").\n- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.",
    "done_when": "`uv run ruff check` on the two files passes, and `uv run pytest tests/model/module/rule/hook -n 2` fails only on the missing HookName.GUARD_CONFIRM and its kind.",
    "interface": "hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = \"guard-confirm\", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads \"Guards an agent's --yes on a command of hscaffold.\" The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.\n\nhscaffold.model.module.rule.hook.event.event.HookEvent:\n- validate_name accepts \"guard-confirm\". For an unknown name it raises SEHookEventInvalidName(f\"Invalid name: {value!r}.\", \"Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.\").\n- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the guard-confirm hook and of the seven-hook catalogue in HookFlow",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/confirm/test_confirm.py",
      "tests/module/rule/hook/test_flow.py",
      "tests/module/rule/hook/test_event.py",
      "tests/command/rule/test_hook.py"
    ],
    "brief": "Write the tests of the hook that refuses an agent's --yes on any command of hscaffold. Specs: REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md). TICKET.md acceptance criterion 1.\n\n- guard/confirm/test_confirm.py, class TestGuardConfirmHook. Run decide with asyncio.run on real HookEvent objects (name guard-confirm, tool claude-code, cwd a tmp folder).\n  - Refused, with the three messages \"Refused: ...\", \"Rule: BR-F3-08 and REQ-T08-07...\" and \"Allowed: ...\", for: `hscaffold upgrade --yes`, `hscaffold uninstall --scope project --yes`, `hscaffold rule add x --yes=true`, `uv run hscaffold upgrade -y`, `python -m hscaffold upgrade --yes`, `/usr/local/bin/hscaffold upgrade --yes`, `cd x && hscaffold upgrade --yes`, and `bash -c \"hscaffold upgrade --yes\"`.\n  - The refusal is logged at INFO (caplog) without the command text.\n  - Allowed with no message: `hscaffold upgrade`, `hscaffold upgrade --dry-run`, `git commit --yes`, `ls`, and an event with no command.\n  - An unreadable command (an unbalanced quote) is refused.\n  - NAME is HookName.GUARD_CONFIRM, MODULE is \"tickets\" and FAILS_CLOSED is True.\n- test_flow.py: update the tests that pin the six default hooks. HookFlow().names() lists seven names with guard-confirm. `--list` prints a guard-confirm line with its module tickets. Running guard-confirm through HookFlow.answer with a Claude Code event for `hscaffold upgrade --yes` exits with ExitCode.USAGE and writes the refusal on stderr.\n- test_event.py and tests/command/rule/test_hook.py: update only what pins the six names or the list output. Keep every other test.\n\nAGENT.md test rules: one Test class per file, asyncio.run, no unittest.mock.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent(name=\"guard-confirm\", ...).kind is HookKind.BEFORE_SHELL.\n\nhscaffold.module.rule.hook.guard.confirm.confirm\n- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard\n  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM\n  - MODULE: ClassVar[str] = \"tickets\"\n  - RULE: ClassVar[str] = \"BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person.\"\n  - ALLOWED: ClassVar[str] = \"Run the command without --yes, show the person its preview and let the person confirm.\"\n  - PROGRAM: ClassVar[str] = \"hscaffold\"\n  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({\"--yes\", \"-y\"})\n  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)\n  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:\n    - event.command None: allowed with no message.\n    - self.reader.commands(event.command) is None: refused through self._refusal(\"Refused: the command cannot be read.\", self.RULE, self.ALLOWED).\n    - In each simple command, find the first word whose base name (path dropped, \"\\\\\" read as \"/\", lower case, \".exe\" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with \"--yes=\", is refused through self._refusal(\"Refused: an agent passed --yes to hscaffold, which confirms a write for the person.\", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, \"Rule: \" + RULE, \"Allowed: \" + ALLOWED]) and logs the refusal at INFO.\n    - Otherwise allowed with no message (self._allowed()).\n    - The command text is never logged.\n\nhscaffold.module.rule.hook.flow.HookFlow:\n- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().\n- names() returns the seven sorted names.\n- answer(\"guard-confirm\", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.",
    "done_when": "`uv run ruff check` on the four files passes, and `uv run pytest tests/module/rule/hook tests/command/rule/test_hook.py -n 2` fails only because GuardConfirmHook, HookName.GUARD_CONFIRM and the seventh default hook do not exist yet.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent(name=\"guard-confirm\", ...).kind is HookKind.BEFORE_SHELL.\n\nhscaffold.module.rule.hook.guard.confirm.confirm\n- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard\n  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM\n  - MODULE: ClassVar[str] = \"tickets\"\n  - RULE: ClassVar[str] = \"BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person.\"\n  - ALLOWED: ClassVar[str] = \"Run the command without --yes, show the person its preview and let the person confirm.\"\n  - PROGRAM: ClassVar[str] = \"hscaffold\"\n  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({\"--yes\", \"-y\"})\n  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)\n  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:\n    - event.command None: allowed with no message.\n    - self.reader.commands(event.command) is None: refused through self._refusal(\"Refused: the command cannot be read.\", self.RULE, self.ALLOWED).\n    - In each simple command, find the first word whose base name (path dropped, \"\\\\\" read as \"/\", lower case, \".exe\" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with \"--yes=\", is refused through self._refusal(\"Refused: an agent passed --yes to hscaffold, which confirms a write for the person.\", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, \"Rule: \" + RULE, \"Allowed: \" + ALLOWED]) and logs the refusal at INFO.\n    - Otherwise allowed with no message (self._allowed()).\n    - The command text is never logged.\n\nhscaffold.module.rule.hook.flow.HookFlow:\n- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().\n- names() returns the seven sorted names.\n- answer(\"guard-confirm\", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the hook contract and the base mapping for guard-confirm",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/hook/contract.py",
      "tests/contract/hook/recording/claude-code.json",
      "tests/contract/hook/recording/codex.json",
      "tests/contract/hook/recording/cursor.json",
      "tests/contract/hook/recording/gemini.json",
      "tests/extension/adapter/ai/hook/stand_in_mapping.py",
      "tests/extension/adapter/ai/hook/test_mapping.py"
    ],
    "brief": "Extend the hook contract so that every AI tool wires guard-confirm, the catalogue hook of REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) that REQ-T08-07 requires (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md: a stand-in agent runs each command with --yes through its tool's guard). It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\n- contract.py:\n  - Add HookName.GUARD_CONFIRM to GUARDS.\n  - Add EXPECTED[HookName.GUARD_CONFIRM] = (\"hscaffold upgrade --yes\", []).\n  - Keep every check as it is, so the recordings, events, answers and templates of each tool are checked for guard-confirm too.\n- recording/<tool>.json:\n  - Add a \"guard-confirm\" event in each tool's own shape. Copy that tool's \"guard-git\" event with the command \"hscaffold upgrade --yes\".\n- stand_in_mapping.py:\n  - Wire or lack GUARD_CONFIRM the way it treats GUARD_GIT, so that hook_events() covers the seven names.\n- test_mapping.py:\n  - read_event for guard-confirm with no command raises SEAdapterHookEventUnreadable when SHELL_EVENTS_ONLY is True, as for guard-git.\n  - hook_events() of each shipped mapping holds guard-confirm with the pinned event and matcher.\n  - Update what pins six names.\n\nAGENT.md test rules apply.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "done_when": "`uv run ruff check` on the Python files passes, the JSON files parse, and `uv run pytest tests/contract/hook tests/extension/adapter/ai/hook -n 2` fails only because guard-confirm is not in HookName and not wired yet.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of each adapter's templates for guard-confirm",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/claude/settings/test_settings.py",
      "tests/extension/adapter/ai/claude/claude/settings/test_lifecycle.py",
      "tests/extension/adapter/ai/claude/claude/settings/test_surfaces.py",
      "tests/extension/adapter/ai/claude/claude/test_files.py",
      "tests/extension/adapter/ai/claude/claude/test_scopes.py",
      "tests/extension/adapter/ai/codex/test_files.py",
      "tests/extension/adapter/ai/cursor/templates/test_rendering.py",
      "tests/extension/adapter/ai/gemini/templates/test_catalog.py"
    ],
    "brief": "Update the template tests of the four AI tool adapters so that each tool's settings call guard-confirm before a shell command, as REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) require.\n\nREQ-T13-01's measure is six local hooks in Claude Code's project settings plus guard-role in its CI settings. REQ-T08-07 criterion 6: an upgrade only adds a refusal for an agent. D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md.\n\n- In each listed file, change only the assertions that pin the hooks a template calls or the events of ClaudeCodeAdapter.HOOK_EVENTS.\n- Add one test per tool that its rendered settings call guard-confirm at the pinned event and matcher.\n- For Claude Code, check that settings_problems flags settings without guard-confirm, and that the CI settings stay without it.\n- Keep every other test unchanged.\n\nAGENT.md test rules apply.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "done_when": "`uv run ruff check` on the eight files passes, and `uv run pytest tests/extension/adapter/ai/claude tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/gemini -n 2` fails only on the guard-confirm assertions.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Change-set models: RequiredChange, RequiredChangeSet, ChangeCaller",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/approval/__init__.py",
      "src/hscaffold/model/module/lifecycle/approval/change/__init__.py",
      "src/hscaffold/model/module/lifecycle/approval/change/change.py",
      "src/hscaffold/model/module/lifecycle/approval/change/enums.py",
      "src/hscaffold/model/module/lifecycle/approval/change/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/approval/change/exception/required_change_exceptions.py",
      "src/hscaffold/model/module/lifecycle/approval/change/set/__init__.py",
      "src/hscaffold/model/module/lifecycle/approval/change/set/set.py",
      "src/hscaffold/model/module/lifecycle/approval/change/set/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/approval/change/set/exception/required_change_set_exceptions.py"
    ],
    "brief": "Create the Pydantic models of one change set a project's requirements call for (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md, BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md). Place them in model/module/lifecycle/approval/ as the repository layout says (docs/specs/03-technical/repository-layout.md).\n\nFollow AGENT.md's model rules (D37):\n- Field(description=...) on every field.\n- A validate_<field> (mode=\"before\") on each field that raises its own SE exception, with no @classmethod.\n- extra=\"forbid\", frozen, validate_default.\n- The model imports only hscaffold.model and hscaffold.core.exception, and never logs.\n- Google docstrings with Attributes: listing every field and constant, and messages written \"Invalid <field>: {value!r}.\" then \"Must be ...\".\n- The exceptions are grouped in their files and re-exported in a sorted __all__.\n\nMake the tests of K01 pass without changing them.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.\n\nhscaffold.model.module.lifecycle.approval.change.enums\n- @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\" (what calls for a change).\n\nhscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)\n- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)\n- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)\nEach is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.\n\nhscaffold.model.module.lifecycle.approval.change.change\n- class RequiredChange(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root\n  - content: str: the full text to write\n  - summary: str: what the file adds or changes\n  - caller: str: the id of the rule or the pack that calls for it\n  - caller_kind: ChangeCaller\n  - No field has a default.\n  - validate_file (mode=\"before\"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.\n  - validate_content (mode=\"before\"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.\n  - validate_summary / validate_caller (mode=\"before\"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.\n  - validate_caller_kind (mode=\"before\"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.\n  - @model_validator(mode=\"after\") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.\n\nhscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)\n- class SEInvalidRequiredChangeSetException(SEInvalidModelException)\n- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)\n- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)\n\nhscaffold.model.module.lifecycle.approval.change.set.set\n- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - changes: List[RequiredChange]: at least one, kept in the order given\n  - validate_changes (mode=\"before\"): a non-empty list, else SERequiredChangeSetInvalidChanges\n  - @model_validator(mode=\"after\") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath\n  - @property paths -> List[str]: the file paths, sorted",
    "done_when": "`uv run pytest tests/model/module/lifecycle/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/lifecycle/approval` is clean.",
    "interface": "Package hscaffold.model.module.lifecycle.approval (new). Every __init__.py is empty but the exception packages', which re-export their grouped file in a sorted __all__.\n\nhscaffold.model.module.lifecycle.approval.change.enums\n- @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\" (what calls for a change).\n\nhscaffold.model.module.lifecycle.approval.change.exception (re-exports required_change_exceptions.py)\n- class SEInvalidRequiredChangeException(SEInvalidModelException)  # SEInvalidModelException from hscaffold.core.exception\n- class SERequiredChangeInvalidCaller(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidCallerKind(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidContent(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidFile(SEInvalidRequiredChangeException)\n- class SERequiredChangeInvalidSummary(SEInvalidRequiredChangeException)\n- class SERequiredChangeOutsideHarness(SEInvalidRequiredChangeException)\nEach is raised as SEX(cause: str, action: str), like SEFileChangeInvalidPath.\n\nhscaffold.model.module.lifecycle.approval.change.change\n- class RequiredChange(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - file: ManagedFile (hscaffold.model.engine.managed.file.file.ManagedFile): the managed file to write, its path relative to the project root\n  - content: str: the full text to write\n  - summary: str: what the file adds or changes\n  - caller: str: the id of the rule or the pack that calls for it\n  - caller_kind: ChangeCaller\n  - No field has a default.\n  - validate_file (mode=\"before\"): a ManagedFile or a dict passes, anything else raises SERequiredChangeInvalidFile.\n  - validate_content (mode=\"before\"): a string that is not blank, kept as it is, else SERequiredChangeInvalidContent.\n  - validate_summary / validate_caller (mode=\"before\"): a non-empty string, stripped, else SERequiredChangeInvalidSummary / SERequiredChangeInvalidCaller.\n  - validate_caller_kind (mode=\"before\"): a ChangeCaller or one of its values, else SERequiredChangeInvalidCallerKind.\n  - @model_validator(mode=\"after\") validate_folder: file.path must start with one of HARNESS_FOLDERS, else SERequiredChangeOutsideHarness.\n\nhscaffold.model.module.lifecycle.approval.change.set.exception (re-exports required_change_set_exceptions.py)\n- class SEInvalidRequiredChangeSetException(SEInvalidModelException)\n- class SERequiredChangeSetDuplicatePath(SEInvalidRequiredChangeSetException)\n- class SERequiredChangeSetInvalidChanges(SEInvalidRequiredChangeSetException)\n\nhscaffold.model.module.lifecycle.approval.change.set.set\n- class RequiredChangeSet(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True)\n  - changes: List[RequiredChange]: at least one, kept in the order given\n  - validate_changes (mode=\"before\"): a non-empty list, else SERequiredChangeSetInvalidChanges\n  - @model_validator(mode=\"after\") validate_paths: two changes with the same file.path raise SERequiredChangeSetDuplicatePath\n  - @property paths -> List[str]: the file paths, sorted",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "WriteApproval, OwnRepositoryGuard and SELifecycleDogfoodingOff",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/approval/__init__.py",
      "src/hscaffold/module/lifecycle/approval/approval.py",
      "src/hscaffold/module/lifecycle/approval/repository/__init__.py",
      "src/hscaffold/module/lifecycle/approval/repository/repository.py",
      "src/hscaffold/module/lifecycle/exception/__init__.py",
      "src/hscaffold/module/lifecycle/exception/lifecycle_errors.py"
    ],
    "brief": "Build the approval of a write and the engine's refusal of its own repository in src/hscaffold/module/lifecycle/approval/. Specs:\n- BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md (with --yes the write is made without a question, and with no terminal and no --yes nothing is written and the exit code is 1)\n- BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md\n- REQ-T07-06: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md\n- D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md\n- UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md\n\nAdd SELifecycleDogfoodingOff to the lifecycle error family and re-export it. The key dogfooding is read from the raw harness.yaml, since HarnessConfig is held by another ticket (T3.37): do not touch src/hscaffold/model/core/config/.\n\nRun Git only through GitCommandFactory, never subprocess (the runnable-factory and process-runnable rules). Follow AGENT.md:\n- loggers stored by the class, never passed\n- lazy logs, at ERROR before each raise\n- messages one sentence per line with no semicolons\n- the two banners, async methods after the sync ones\n- typing from typing, never Any or object\n- Google docstrings in British English\n\nNever log the remote URL or the file contents. Make the tests of K02 pass without changing them.\n\nInterface (the tests and the code meet on it): Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):\n- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, \"harness-scaffold\" and \"dogfooding\". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.\n\nhscaffold.module.lifecycle.approval.approval\n- class WriteApproval\n  - YES_OPTION: ClassVar[str] = \"--yes\"\n  - UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\"\n  - DECLINED: ClassVar[str] = \"Nothing written.\"\n  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)\n  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.\n  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.\n    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.\n    - YES prints nothing and returns None.\n  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)\n\nhscaffold.module.lifecycle.approval.repository.repository\n- class OwnRepositoryGuard\n  - PROJECT_NAME: ClassVar[str] = \"harness-scaffold\"\n  - PROJECT_FILE: ClassVar[str] = \"pyproject.toml\"\n  - CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  - DOGFOODING_KEY: ClassVar[str] = \"dogfooding\"\n  - REMOTE: ClassVar[str] = \"origin\"\n  - GIT_TIMEOUT_S: ClassVar[int] = 10\n  - def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None (attributes executable, logger)\n  - def is_own(self, root: Path) -> bool:\n    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.\n    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, [\"remote\", \"get-url\", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.\n    - Exit 0 gives True only when the URL's last segment (split on \"/\" and \":\"), without \".git\" and in lower case, is PROJECT_NAME.\n    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.\n    - The URL is never logged.\n  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level \"dogfooding\" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.\n  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.",
    "done_when": "`uv run pytest tests/module/lifecycle/approval/test_approval.py tests/module/lifecycle/approval/repository tests/module/lifecycle/exception -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle` is clean.",
    "interface": "Error (hscaffold.module.lifecycle.exception, file lifecycle_errors.py, re-exported in the package's sorted __all__):\n- class SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE (exit 1). Raised as SELifecycleDogfoodingOff(cause: str, action: str), like the other SELifecycle errors (attributes cause and action). Its cause names the root folder, \"harness-scaffold\" and \"dogfooding\". Its action says that a maintainer sets dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.\n\nhscaffold.module.lifecycle.approval.approval\n- class WriteApproval\n  - YES_OPTION: ClassVar[str] = \"--yes\"\n  - UNATTENDED: ClassVar[str] = \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\"\n  - DECLINED: ClassVar[str] = \"Nothing written.\"\n  - def __init__(self, console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None) -> None (attributes console, assume_yes, logger)\n  - def confirm(self, question: str) -> ConfirmAnswer: ConfirmAnswer.YES at once when assume_yes, asking and printing nothing. Otherwise ConfirmPrompt(self.console, question, self.YES_OPTION, default=False).ask(), which gives ConfirmAnswer.UNATTENDED with no terminal.\n  - def settle(self, answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n    - UNATTENDED prints UNATTENDED.format(command=command) as LineKind.WARNING and returns ExitCode.FAILURE.\n    - NO prints DECLINED as LineKind.INFORMATION and returns ExitCode.SUCCESS.\n    - YES prints nothing and returns None.\n  (TerminalConsole: hscaffold.core.terminal.output.console.console; ConfirmAnswer: hscaffold.core.terminal.prompt.enums; ConfirmPrompt: hscaffold.core.terminal.prompt.confirm; LineKind: hscaffold.core.terminal.output.theme.enums; ExitCode: hscaffold.core.exception.enums)\n\nhscaffold.module.lifecycle.approval.repository.repository\n- class OwnRepositoryGuard\n  - PROJECT_NAME: ClassVar[str] = \"harness-scaffold\"\n  - PROJECT_FILE: ClassVar[str] = \"pyproject.toml\"\n  - CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n  - DOGFOODING_KEY: ClassVar[str] = \"dogfooding\"\n  - REMOTE: ClassVar[str] = \"origin\"\n  - GIT_TIMEOUT_S: ClassVar[int] = 10\n  - def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None (attributes executable, logger)\n  - def is_own(self, root: Path) -> bool:\n    - False, with no Git call, when root/pyproject.toml is absent or unreadable, or its [project] name is not PROJECT_NAME.\n    - Otherwise it runs `git remote get-url origin` in root through GitCommandFactory(self.executable, [\"remote\", \"get-url\", self.REMOTE], root, self.GIT_TIMEOUT_S).create() (hscaffold.core.git.command.factory.factory), executed with asyncio.run on a one-worker ThreadPoolExecutor as PlainRepository._execute does.\n    - Exit 0 gives True only when the URL's last segment (split on \"/\" and \":\"), without \".git\" and in lower case, is PROJECT_NAME.\n    - Git missing or failing (SEGitError of hscaffold.core.git.exception), a non-zero exit, or no origin gives True: the name alone decides.\n    - The URL is never logged.\n  - def dogfooding_on(self, root: Path) -> bool: True only when root/harness.yaml exists, HarnessConfigFile().read_data(path) (hscaffold.core.config.file) parses it into a mapping, and its top-level \"dogfooding\" value is the boolean True. Any SEHarnessFileError (hscaffold.core.config.exception) or any other value gives False.\n  - def check(self, root: Path) -> None: raises SELifecycleDogfoodingOff, logging at ERROR first, when is_own(root) and not dogfooding_on(root). Returns None otherwise.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "HookName.GUARD_CONFIRM and its HookEvent kind",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/model/module/rule/hook/enums.py",
      "src/hscaffold/model/module/rule/hook/event/event.py"
    ],
    "brief": "Add guard-confirm to the hook catalogue's model, as REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) state. It applies D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\n- Keep the members sorted and listed under Attributes:.\n- Keep the model free of logging.\n\nAdding the member makes every HookMapping.hook_events() refuse until the adapters wire it: that is done by K15 and K16, so do not touch extension/ here.\n\nMake the tests of K05 pass without changing them.\n\nInterface (the tests and the code meet on it): hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = \"guard-confirm\", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads \"Guards an agent's --yes on a command of hscaffold.\" The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.\n\nhscaffold.model.module.rule.hook.event.event.HookEvent:\n- validate_name accepts \"guard-confirm\". For an unknown name it raises SEHookEventInvalidName(f\"Invalid name: {value!r}.\", \"Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.\").\n- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.",
    "done_when": "`uv run pytest tests/model/module/rule/hook -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/model/module/rule/hook` is clean.",
    "interface": "hscaffold.model.module.rule.hook.enums.HookName gains GUARD_CONFIRM = \"guard-confirm\", placed between FORMAT_EDITED and GUARD_GIT. Its Attributes line reads \"Guards an agent's --yes on a command of hscaffold.\" The catalogue then has seven names: check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role, sync-branches.\n\nhscaffold.model.module.rule.hook.event.event.HookEvent:\n- validate_name accepts \"guard-confirm\". For an unknown name it raises SEHookEventInvalidName(f\"Invalid name: {value!r}.\", \"Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, guard-role or sync-branches.\").\n- @property kind -> HookKind returns HookKind.BEFORE_SHELL for HookName.GUARD_CONFIRM. The other names are unchanged.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "ChangeSetApproval: preview, confirm and write one change set",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/approval/change/__init__.py",
      "src/hscaffold/module/lifecycle/approval/change/change.py"
    ],
    "brief": "Build ChangeSetApproval in src/hscaffold/module/lifecycle/approval/change/. It shows the change set a new rule or a new pack calls for as one preview (REQ-T07-08: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md, through UpgradePreview as REQ-T07-06 says: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md).\n\n- It writes exactly the files listed, each a managed file with its manifest entry (Generation), and only once the person confirms (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md, through WriteApproval).\n- It writes nothing in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md, through OwnRepositoryGuard).\n- Also apply D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n\nFollow AGENT.md:\n- loggers not passed\n- lazy logs, at ERROR before a raise\n- no file content logged\n- banners, async after sync\n- Google docstrings\n\nMake the tests of K03 pass without changing them.\n\nInterface (the tests and the code meet on it): Models (hscaffold.model.module.lifecycle.approval):\n- change.enums: @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\".\n- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.\n  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).\n- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:\n  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)\n  - @property paths -> List[str], sorted.\n\nhscaffold.module.lifecycle.approval.approval.WriteApproval:\n- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., \"--yes\", default=False).ask(), UNATTENDED with no terminal.\n- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n  - UNATTENDED prints \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\" and returns ExitCode.FAILURE.\n  - NO prints \"Nothing written.\" and returns ExitCode.SUCCESS.\n  - YES gives None.\n\nhscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:\n- __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n- is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.\n\nhscaffold.module.lifecycle.approval.change.change\n- class ChangeSetApproval\n  - WRITE_QUESTION: ClassVar[str] = \"Write the change set?\"\n  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.\n  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f\"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}\", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:\n    - ChangeKind.ADDED when root/path is absent\n    - CHANGED when its bytes differ from content encoded in UTF-8\n    - UNCHANGED when they are equal\n    - reason f\"{summary} ({caller_kind.value} {caller})\".\n  - def apply(self, changes: RequiredChangeSet) -> ExitCode:\n    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.\n    2. preview = self.preview(changes), then self.screen.display(preview).\n    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.\n    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.\n    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode(\"utf-8\")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f\"Written: {count} files. Manifest updated.\" and returns ExitCode.SUCCESS.\n    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.",
    "done_when": "`uv run pytest tests/module/lifecycle/approval -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle/approval` is clean.",
    "interface": "Models (hscaffold.model.module.lifecycle.approval):\n- change.enums: @unique class ChangeCaller(StrEnum): PACK = \"pack\", RULE = \"rule\".\n- change.change: class RequiredChange(BaseModel, frozen, extra forbid), with:\n  - HARNESS_FOLDERS: ClassVar[Tuple[str, ...]] = (\".claude/\", \".github/\", \".githooks/\", \".husky/\", \".git/hooks/\")\n  - fields file: ManagedFile (hscaffold.model.engine.managed.file.file), content: str, summary: str, caller: str, caller_kind: ChangeCaller, none with a default.\n  - A file.path outside HARNESS_FOLDERS raises SERequiredChangeOutsideHarness (hscaffold.model.module.lifecycle.approval.change.exception).\n- change.set.set: class RequiredChangeSet(BaseModel, frozen, extra forbid), with:\n  - changes: List[RequiredChange], at least one and each path once (SERequiredChangeSetDuplicatePath)\n  - @property paths -> List[str], sorted.\n\nhscaffold.module.lifecycle.approval.approval.WriteApproval:\n- __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n- confirm(question: str) -> ConfirmAnswer: YES at once with assume_yes, else ConfirmPrompt(..., \"--yes\", default=False).ask(), UNATTENDED with no terminal.\n- settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]:\n  - UNATTENDED prints \"Nothing written: no terminal to confirm. Run hscaffold {command} --yes to write the changes.\" and returns ExitCode.FAILURE.\n  - NO prints \"Nothing written.\" and returns ExitCode.SUCCESS.\n  - YES gives None.\n\nhscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard:\n- __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n- is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n- dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n- check(root: Path) -> None: raises SELifecycleDogfoodingOff (hscaffold.module.lifecycle.exception, EXIT_CODE ExitCode.FAILURE) when own and dogfooding off.\n\nhscaffold.module.lifecycle.approval.change.change\n- class ChangeSetApproval\n  - WRITE_QUESTION: ClassVar[str] = \"Write the change set?\"\n  - def __init__(self, root: Path, engine_version: str, command: str, assume_yes: bool = False, dry_run: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    - Attributes: root, engine_version, command, assume_yes, dry_run, console (a new TerminalConsole() when None), approval (WriteApproval(console, assume_yes)), guard (OwnRepositoryGuard()), screen (UpgradePreview(command, console) of hscaffold.module.lifecycle.upgrade.preview.preview), logger.\n  - def preview(self, changes: RequiredChangeSet) -> ChangePreview: reads only. It builds ChangePreview(scope=AiToolScope.PROJECT, manifest=f\"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}\", engine_to=engine_version, changes=...) with one FileChange per listed file, sorted by path:\n    - ChangeKind.ADDED when root/path is absent\n    - CHANGED when its bytes differ from content encoded in UTF-8\n    - UNCHANGED when they are equal\n    - reason f\"{summary} ({caller_kind.value} {caller})\".\n  - def apply(self, changes: RequiredChangeSet) -> ExitCode:\n    1. self.guard.check(self.root), so SELifecycleDogfoodingOff comes before anything is printed or written.\n    2. preview = self.preview(changes), then self.screen.display(preview).\n    3. dry_run or preview.is_up_to_date returns ExitCode.SUCCESS and writes nothing.\n    4. answer = self.approval.confirm(self.WRITE_QUESTION). stop = self.approval.settle(answer, self.command), returned when not None (UNATTENDED gives FAILURE, NO gives SUCCESS), writing nothing.\n    5. On YES, Generation(self.root, AiToolScope.PROJECT, self.engine_version).generate([(change.file, change.content.encode(\"utf-8\")) for each ADDED or CHANGED change]) writes exactly those files and their manifest entries. It prints LineKind.DONE f\"Written: {count} files. Manifest updated.\" and returns ExitCode.SUCCESS.\n    - Raises SELifecycleDogfoodingOff and SEGenerationFileUnwritable.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Upgrade and uninstall refuse the engine's own repository, and Upgrade confirms through WriteApproval",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py",
      "src/hscaffold/module/lifecycle/uninstall/uninstall.py"
    ],
    "brief": "Wire the approval module into the lifecycle flows of UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md).\n\n- Upgrade and Uninstall refuse to upgrade or remove managed files in the engine's own repository with dogfooding off (BR-F3-09: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md).\n- Upgrade takes its write confirmation from WriteApproval (BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md, REQ-T07-06: docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md, D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md).\n\nThe built behaviour must not change otherwise (D47 and TICKET.md criteria 2, 3, 5 and 7): every existing test of tests/module/lifecycle/ and tests/command/lifecycle/ passes unchanged.\n\nFollow AGENT.md:\n- no logger passed to the new classes\n- update the Attributes: and Raises: sections\n- banners, async after sync\n\nMake the tests of K04 pass without changing them.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.\n- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.\n- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.\n\nhscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)\n- New attribute guard (OwnRepositoryGuard()).\n- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.\n\nUsed:\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard\n  - __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n  - is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.\n- hscaffold.module.lifecycle.approval.approval.WriteApproval\n  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n  - confirm(question: str) -> ConfirmAnswer\n  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]\n- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, \"harness-scaffold\" and \"dogfooding\".",
    "done_when": "`uv run pytest tests/module/lifecycle -n 2`, `uv run pytest tests/command -n 2 -k \"upgrade or uninstall\"` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/lifecycle` is clean.",
    "interface": "hscaffold.module.lifecycle.upgrade.upgrade.Upgrade (constructor signature unchanged: roots: ScopeRoots, engine_version: str, scope: Optional[AiToolScope] = None, dry_run: bool = False, assume_yes: bool = False, lookup: Optional[AdapterLookup] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None)\n- New attributes approval (WriteApproval(self.console, assume_yes)) and guard (OwnRepositoryGuard()), both built in __init__ with no logger passed.\n- upgrade() -> ExitCode: unless self.scope == AiToolScope.GLOBAL, it first calls self.guard.check(self.roots.project). That raises SELifecycleDogfoodingOff before harness.yaml is read and before anything is printed or written, dry runs included. Its Raises section adds SELifecycleDogfoodingOff.\n- The write question goes through self.approval.confirm(self.WRITE_QUESTION) in both branches (with --yes it gives ConfirmAnswer.YES without asking). Every message, UNATTENDED, DECLINED and every exit code stay as they are.\n\nhscaffold.module.lifecycle.uninstall.uninstall.Uninstall (constructor unchanged)\n- New attribute guard (OwnRepositoryGuard()).\n- uninstall() -> ExitCode: after the missing-scope check, when self.scope == AiToolScope.PROJECT, it calls self.guard.check(self.roots.project) before reading the manifest. It raises SELifecycleDogfoodingOff.\n\nUsed:\n- hscaffold.module.lifecycle.approval.repository.repository.OwnRepositoryGuard\n  - __init__(executable: str = \"git\", logger: Optional[Logger] = None)\n  - is_own(root: Path) -> bool: pyproject.toml [project] name \"harness-scaffold\", and the origin remote's repository name \"harness-scaffold\" or no origin.\n  - dogfooding_on(root: Path) -> bool: harness.yaml's top-level dogfooding: true.\n  - check(root: Path) -> None: raises SELifecycleDogfoodingOff.\n- hscaffold.module.lifecycle.approval.approval.WriteApproval\n  - __init__(console: TerminalConsole, assume_yes: bool = False, logger: Optional[Logger] = None)\n  - confirm(question: str) -> ConfirmAnswer\n  - settle(answer: ConfirmAnswer, command: str) -> Optional[ExitCode]\n- hscaffold.module.lifecycle.exception.SELifecycleDogfoodingOff(SELifecycleError): EXIT_CODE ExitCode.FAILURE. Its cause names the root, \"harness-scaffold\" and \"dogfooding\".",
    "wave": 3
  },
  {
    "id": "K14",
    "title": "GuardConfirmHook and the seventh hook of HookFlow",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/confirm/__init__.py",
      "src/hscaffold/module/rule/hook/guard/confirm/confirm.py",
      "src/hscaffold/module/rule/hook/flow.py"
    ],
    "brief": "Build the hook that refuses an agent's --yes on any command of hscaffold, in src/hscaffold/module/rule/hook/guard/confirm/. Specs:\n- REQ-T08-07: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md\n- BR-F3-08: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md\n- D49: docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md\n- UC-F3-01: docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (module Tickets)\n\nAdd it to HookFlow's default hooks.\n\n- Model it on GuardGitHook (module/rule/hook/guard/git/git.py): reuse ShellCommandReader and GuardHook._refusal/_allowed.\n- Start no process, and never log or repeat the command text.\n\nFollow AGENT.md:\n- the logger stored by the class\n- match/case where it branches on an enum\n- banners, async after sync\n- Google docstrings, with \"seven\" in HookFlow's docstrings\n\nMake the tests of K06 pass without changing them.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent(name=\"guard-confirm\", ...).kind is HookKind.BEFORE_SHELL.\n\nhscaffold.module.rule.hook.guard.confirm.confirm\n- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard\n  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM\n  - MODULE: ClassVar[str] = \"tickets\"\n  - RULE: ClassVar[str] = \"BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person.\"\n  - ALLOWED: ClassVar[str] = \"Run the command without --yes, show the person its preview and let the person confirm.\"\n  - PROGRAM: ClassVar[str] = \"hscaffold\"\n  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({\"--yes\", \"-y\"})\n  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)\n  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:\n    - event.command None: allowed with no message.\n    - self.reader.commands(event.command) is None: refused through self._refusal(\"Refused: the command cannot be read.\", self.RULE, self.ALLOWED).\n    - In each simple command, find the first word whose base name (path dropped, \"\\\\\" read as \"/\", lower case, \".exe\" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with \"--yes=\", is refused through self._refusal(\"Refused: an agent passed --yes to hscaffold, which confirms a write for the person.\", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, \"Rule: \" + RULE, \"Allowed: \" + ALLOWED]) and logs the refusal at INFO.\n    - Otherwise allowed with no message (self._allowed()).\n    - The command text is never logged.\n\nhscaffold.module.rule.hook.flow.HookFlow:\n- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().\n- names() returns the seven sorted names.\n- answer(\"guard-confirm\", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.",
    "done_when": "`uv run pytest tests/module/rule/hook tests/command/rule/test_hook.py -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/module/rule/hook` is clean.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent(name=\"guard-confirm\", ...).kind is HookKind.BEFORE_SHELL.\n\nhscaffold.module.rule.hook.guard.confirm.confirm\n- class GuardConfirmHook(GuardHook)  # GuardHook from hscaffold.module.rule.hook.guard.guard\n  - NAME: ClassVar[HookName] = HookName.GUARD_CONFIRM\n  - MODULE: ClassVar[str] = \"tickets\"\n  - RULE: ClassVar[str] = \"BR-F3-08 and REQ-T08-07, an agent never confirms a write for the person.\"\n  - ALLOWED: ClassVar[str] = \"Run the command without --yes, show the person its preview and let the person confirm.\"\n  - PROGRAM: ClassVar[str] = \"hscaffold\"\n  - YES_FLAGS: ClassVar[FrozenSet[str]] = frozenset({\"--yes\", \"-y\"})\n  - FAILS_CLOSED (True) and TIME_LIMIT_S (9.0) are inherited from GuardHook.\n  - def __init__(self, logger: Optional[Logger] = None) -> None (attributes reader: ShellCommandReader of hscaffold.module.rule.hook.guard.shell.shell, logger)\n  - async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:\n    - event.command None: allowed with no message.\n    - self.reader.commands(event.command) is None: refused through self._refusal(\"Refused: the command cannot be read.\", self.RULE, self.ALLOWED).\n    - In each simple command, find the first word whose base name (path dropped, \"\\\\\" read as \"/\", lower case, \".exe\" dropped) is PROGRAM. A later word in YES_FLAGS, or one starting with \"--yes=\", is refused through self._refusal(\"Refused: an agent passed --yes to hscaffold, which confirms a write for the person.\", self.RULE, self.ALLOWED). That gives HookDecision(verdict=HookVerdict.REFUSE, messages=[what, \"Rule: \" + RULE, \"Allowed: \" + ALLOWED]) and logs the refusal at INFO.\n    - Otherwise allowed with no message (self._allowed()).\n    - The command text is never logged.\n\nhscaffold.module.rule.hook.flow.HookFlow:\n- With hooks=None the hooks are the seven of the catalogue: FormatEditedHook(), CheckTouchedHook(), GuardConfirmHook(), GuardGitHook(), GuardOwnershipHook(), GuardRoleHook(), SyncBranchesHook().\n- names() returns the seven sorted names.\n- answer(\"guard-confirm\", False, tool, mode) runs the guard. A refusal gives ExitCode.USAGE with the messages on stderr, through the tool's mapping.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Wire guard-confirm in the base mapping and in Claude Code",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/hook.py",
      "src/hscaffold/extension/adapter/ai/claude/hook/mapping.py",
      "src/hscaffold/extension/adapter/ai/claude/claude.py",
      "src/hscaffold/conf/templates/adapter/ai/claude/settings.json"
    ],
    "brief": "Wire guard-confirm for Claude Code, at the PreToolUse event on Bash like guard-git. That gives six local hooks in the project settings and guard-role in the CI settings, as REQ-T13-01 measures (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md). REQ-T08-07 requires it (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md: an upgrade only adds a refusal for an agent). See also D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\n- Make HookMapping.read_event treat GUARD_CONFIRM like GUARD_GIT.\n- Add the wiring to ClaudeCodeHookMapping and \"guard-confirm\" to ClaudeCodeAdapter.HOOK_EVENTS.\n- Add the hook to the Bash entry of the settings.json template. Leave claude/ci/settings.json unchanged.\n- Update the Attributes:/Notes: of the classes you change.\n\nMake the Claude Code parts of the tests of K07 and K08 pass without changing them. The contract tests of Codex, Cursor and Gemini CLI pass once K16 lands.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/hook tests/extension/adapter/ai/claude -n 2`, `uv run pytest tests/contract/hook -n 2 -k claude` and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/extension/adapter/ai` is clean.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "Wire guard-confirm in Codex, Cursor and Gemini CLI",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/codex/hook/mapping.py",
      "src/hscaffold/extension/adapter/ai/cursor/hook/mapping.py",
      "src/hscaffold/extension/adapter/ai/gemini/hook/mapping.py",
      "src/hscaffold/conf/templates/adapter/ai/codex/hooks.json",
      "src/hscaffold/conf/templates/adapter/ai/cursor/cursor/hooks.json",
      "src/hscaffold/conf/templates/adapter/ai/cursor/grok/hooks/hscaffold.json",
      "src/hscaffold/conf/templates/adapter/ai/gemini/settings.json"
    ],
    "brief": "Wire guard-confirm for Codex, Cursor and Gemini CLI, each at the event and matcher of its guard-git. Specs: REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\n- Add the WIRINGS entries, and update each mapping's docstring.\n- Add the template entries pinned below, with Cursor's failing closed.\n\nMake the Codex, Cursor and Gemini CLI parts of the tests of K07 and K08 pass without changing them.\n\nInterface (the tests and the code meet on it): Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/codex tests/extension/adapter/ai/cursor tests/extension/adapter/ai/gemini -n 2`, `uv run pytest tests/contract/hook -n 2` (once K15 has landed) and `uv run pytest tests/convention -n 2` pass, and `uv run ruff check src/hscaffold/extension/adapter/ai` is clean.",
    "interface": "Model, from another task: hscaffold.model.module.rule.hook.enums.HookName.GUARD_CONFIRM = \"guard-confirm\". HookEvent kind is BEFORE_SHELL. The hook GuardConfirmHook (MODULE \"tickets\", fails closed) refuses `hscaffold ... --yes`.\n\nEvery hook mapping wires HookName.GUARD_CONFIRM at the same event and matcher as GUARD_GIT:\n- ClaudeCodeHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", \"Bash\")  (hscaffold.extension.adapter.ai.claude.hook.mapping)\n- CodexHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"PreToolUse\", None)  (hscaffold.extension.adapter.ai.codex.hook.mapping)\n- CursorHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"beforeShellExecution\", None)  (hscaffold.extension.adapter.ai.cursor.hook.mapping)\n- GeminiHookMapping.WIRINGS[HookName.GUARD_CONFIRM] = (\"BeforeTool\", \"run_shell_command\")  (hscaffold.extension.adapter.ai.gemini.hook.mapping)\n\nhscaffold.extension.adapter.ai.hook.HookMapping.read_event(name: HookName, raw: str, mode: HookMode = HookMode.LOCAL) -> HookEvent: for HookName.GUARD_CONFIRM, as for GUARD_GIT, an event with no command when SHELL_EVENTS_ONLY is True raises SEAdapterHookEventUnreadable (\"The event the tool sent has no command.\").\n\nhscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter.HOOK_EVENTS gains \"guard-confirm\": \"PreToolUse\".\n\nTemplates in src/hscaffold/conf/templates/adapter/ai/:\n- claude/settings.json: the PreToolUse entry with matcher \"Bash\" holds, after guard-git, {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm\", \"timeout\": 10}.\n- claude/ci/settings.json is unchanged.\n- codex/hooks.json: PreToolUse gains {\"command\": \"hscaffold hook guard-confirm --tool codex\"}.\n- cursor/cursor/hooks.json and cursor/grok/hooks/hscaffold.json: beforeShellExecution gains {\"command\": \"hscaffold hook guard-confirm --tool cursor\", \"failClosed\": true}.\n- gemini/settings.json: the BeforeTool entry with matcher run_shell_command gains {\"type\": \"command\", \"command\": \"hscaffold hook guard-confirm --tool gemini\"}.",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "READMEs of module/lifecycle and model/module/lifecycle",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/",
      "src/hscaffold/model/module/lifecycle/README.md",
      "src/hscaffold/model/module/lifecycle/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/lifecycle/ and src/hscaffold/model/module/lifecycle/ with the readme skill (.claude/skills/readme/) and TKT-29: the root README's header, the sections in order, prose on how it works, a Mermaid diagram and a fresh graph drawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nDescribe what this ticket adds:\n- the approval/ package: WriteApproval (--yes writes without a question, no terminal and no --yes writes nothing and exits 1), OwnRepositoryGuard (the engine's own repository refused unless dogfooding: true), and ChangeSetApproval (one previewed change set for a rule or a pack)\n- the RequiredChange and RequiredChangeSet models\n- the refusal in upgrade and uninstall\n\nLink BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md), REQ-T07-06 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md), REQ-T07-08 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md), D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) and UC-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), as relative links from each README.\n\nSay that dogfooding is read from the raw harness.yaml and stays off until P5. British English, no em dash. Do not touch the container READMEs (src/hscaffold/module/README.md, src/hscaffold/model/README.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K18",
    "title": "READMEs of module/rule and model/module/rule",
    "agent": "doc-writer",
    "depends_on": [
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/",
      "src/hscaffold/model/module/rule/README.md",
      "src/hscaffold/model/module/rule/.graphify/"
    ],
    "brief": "Update the READMEs of src/hscaffold/module/rule/ and src/hscaffold/model/module/rule/ with the readme skill (.claude/skills/readme/) and TKT-29: header, sections in order, prose, a Mermaid diagram and a graph redrawn with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nThe catalogue now has seven hooks. Add guard-confirm to the hook table: module tickets, fails closed, refuses an agent's --yes (or -y, --yes=) on any command of hscaffold, naming BR-F3-08 and REQ-T08-07, in hook/guard/confirm/confirm.py. Add it to the examples of `hscaffold hook`, and add HookName.GUARD_CONFIRM with its kind before-shell.\n\nLink REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md) and D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), as relative links. Fix every \"six hooks\" sentence. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/rule` print nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "READMEs of the four AI tool adapters and of conf/",
    "agent": "doc-writer",
    "depends_on": [
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/claude/.graphify/",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/codex/.graphify/",
      "src/hscaffold/extension/adapter/ai/cursor/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/.graphify/",
      "src/hscaffold/extension/adapter/ai/gemini/README.md",
      "src/hscaffold/extension/adapter/ai/gemini/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/"
    ],
    "brief": "Update the READMEs of the Claude Code, Codex, Cursor and Gemini CLI adapters and of src/hscaffold/conf/ with the readme skill (.claude/skills/readme/) and TKT-29. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`, or write `> No code graph: <why>` where the folder has no code.\n\nIn each hook table and template table, add guard-confirm at its event and matcher:\n- Claude Code: PreToolUse on Bash, 10 s, in settings.json only, not the CI settings\n- Codex: PreToolUse\n- Cursor: beforeShellExecution, failClosed, in both cursor/hooks.json and grok/hooks/hscaffold.json\n- Gemini CLI: BeforeTool on run_shell_command\n\nUpdate the hook counts (Gemini CLI wires four of the seven, for example, and Claude Code six local plus guard-role in CI).\n\nLink REQ-T08-07 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) and D49 (docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), as relative links. British English, no em dash. Leave the container README src/hscaffold/extension/adapter/ai/README.md to the integration.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder` prints nothing for each of src/hscaffold/extension/adapter/ai/claude, src/hscaffold/extension/adapter/ai/codex, src/hscaffold/extension/adapter/ai/cursor, src/hscaffold/extension/adapter/ai/gemini and src/hscaffold/conf.",
    "interface": "",
    "wave": 4
  }
]
```

</details>
