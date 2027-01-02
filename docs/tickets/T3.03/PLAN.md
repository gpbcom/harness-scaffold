# 🎫 T3.03: Hooks that format and check edited files, per language pack

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📝 UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)
- [📏 BR-F7-03](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)
- [📌 REQ-T13-02](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md)
- [🔌 I-T13-01 Hook contract](../../specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md)
- [⚙️ T13 AI tool settings and hooks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.03 builds `hscaffold hook <name>` with two hooks, `format-edited` and `check-touched`, for UC-F7-04, BR-F7-03, REQ-T13-01, REQ-T13-02 and I-T13-01. Each language pack declares its hooks as data in a `hook/hook-set.yaml` file.

Code layers:
- **Models (D37):** the pack data (`HookFormatter`, `HookCheck`, `HookSet`) goes in `model/language/pack/hook/`. The hook contract (`HookName`, `HookVerdict`, `HookEvent`, `HookDecision`) goes in `model/rule/hook/`.
- **Configuration:** a `rules.hooks` section (`format`, `check`, `max-fix-rounds`, default 2) in `model/config/rule/hook/`.
- **Rules module:** `module/rule/hook/` holds the `Hook` base, the event reader, the hook-set file reader, `FormatEditedHook` (in `format/`), `CheckTouchedHook` (in `check/`, with its worktree reader and fix-round counter) and `HookFlow`. Processes run only through the existing `FixedCommandFactory` and `GitProcess`.
- **Command:** `HookCommand`, in `command/hook/hook.py` because `command/` is at the limit of five files, registered in `HscaffoldCommand`.

Wave 1 has 8 test-writer tasks. The 9 implementer tasks depend on their tests and on the models and module base. Four doc-writer tasks then update the READMEs and graphs of the folders whose code changed.

## 🧐 Assumptions

- Q10 (hooks on Windows) is still open: the command name `hscaffold hook <name>` and the frozen binary are its Proposed answer, taken here as written.
- The hook names `format-edited` and `check-touched` and the keys `rules.hooks.format`, `rules.hooks.check` and `rules.hooks.max-fix-rounds` (default 2) are Proposed in UC-F7-04 and REQ-T13-01, taken as written.
- The roadmap row names the format step only for `src/hscaffold/module/rule/hook/format/`; where the check step of UC-F7-04 (layers touched, two fix rounds) is built is not stated, so it is taken as part of the same command and the pack hook sets.
- Which formatter and which layer checks each pack uses is not stated; none is invented, and each pack declares its own as pack data.
- The wiring of the hooks into each AI tool's settings belongs to the adapters (REQ-T13-01), and is not built here.
- `src/hscaffold/command/` already holds five Python files (`hscaffold.py`, `lifecycle.py`, `uninstall.py`, `upgrade.py`, `doctor.py`), and `tests/command/` holds five too. The command named `command/hook.py` in TICKET.md is therefore placed at `src/hscaffold/command/hook/hook.py`, as `command/rule/rule.py` is, with its tests in `tests/command/hook/`. `command/hscaffold.py` changes to register it.
- Each pack's hook set is pack data in `src/hscaffold/pack/<pack>/hook/hook-set.yaml` (AGENT.md: data goes in YAML). The rules module reads it beside the pack's module, as `interview.yaml` is read, so the `LanguagePack` interface (I-T02-01) and its twelve operations stay unchanged. `PythonPack.hook_commands` stays empty, and `TypeScriptToolchain.hooks_of` is left as it is.
- The specifications name no formatter or check. Each pack's are taken from its existing toolchain (T2.02, T2.03) and from the source project's `.claude/hooks/formatters.json`:
- Python: `uv run ruff format`, which needs `pyproject.toml`; ruff check, ruff format --check, mypy, and pytest --collect-only on tests.
- TypeScript: `pnpm exec prettier --write`, which needs `package.json` and `node_modules/.bin/prettier`; eslint, prettier --check, and `pnpm run typecheck`.
- The cost classes follow the toolchains' heavy and light commands.
- The check hook has no heavy-work slot to wait for yet (BR-F5-09). Heavy checks (Python's mypy and pytest collection) are not run by `check-touched`: they are reported as left to the verifier, which is flow 6b's degraded path.
- Until the AI tool adapters provide `read_event` and `write_decision` (I-T13-01; the wiring belongs to the adapters, REQ-T13-01), `HookEventReader` reads Claude Code's event shape (`cwd`, `tool_input.file_path`, `agent_id`).
- `HookEvent` carries only the fields the two hooks read: name, tool, cwd, paths and agent_id.
- `--tool` defaults to `claude`, and `--mode` to `local`.
- `--list` prints each hook with its module only. The event of each tool comes with the adapters.
- The project root of a hook is the `cwd` the tool sends. Edited paths are made relative to it in POSIX form, so the same hook behaves the same on every system (NFR-PLAT-01).
- The errors `SEHookUnknown` and `SEHookEventUnreadable` of I-T13-01 are named `SEHookUnknownError` and `SEHookEventUnreadableError`, after AGENT.md's error-family names, in `module/rule/exception/hook_errors.py`. `SEHookTimeout` is not built: a timeout becomes a message, and the hook still allows.
- Exit codes: allow is 0. Report and refuse are 2, Claude Code's blocking code (I-T13-01), returned as `ExitCode.USAGE`, whose value is 2. An unknown hook exits 2 (REQ-T13-01, AC 5).
- Time limits per command: 120 s for the formatter (UC-F7-04), and 300 s for each check of `check-touched` (REQ-T13-02, AC 4). UC-F7-04's 1,800 s is the tool-side limit of the whole hook, which belongs to the adapters' settings.
- `rules.hooks.max-fix-rounds` gets the bounds 0 to 10 (`FIX_ROUNDS_MIN`/`MAX`), which the specifications do not give. `format` and `check` default to true and `max-fix-rounds` to 2, as Proposed in UC-F7-04.
- Fix rounds are counted in a file of the worker's git dir (`hscaffold-check-touched-rounds`), as the source project's TKT-13 hook does, and reset when the checks pass. The hook acts only in a linked worktree, and allows elsewhere.
- To guarantee that a failed or timed-out formatter 'leaves the file as it is' (flow 3b, TICKET AC 5), the hook writes back the bytes it read before the run.
- Hooks fail open, as `format-edited` and `check-touched` are no guards (REQ-T13-02, AC 3): an unreadable event, or a missing or invalid `harness.yaml` (which then gives the defaults), exits 0. With `modules.rules: false`, no hook runs.
- The rules module imports the orchestrator's `FixedCommandFactory` and `GitProcess` to run processes, one AsyncRunnable per run built by its factory. No layer rule of AGENT.md forbids `module` importing `orchestrator`.
- Container READMEs (`src/hscaffold/README.md`, `src/hscaffold/model/README.md`, `src/hscaffold/module/README.md`) belong to no task, as the run redraws them. `src/hscaffold/pack/README.md` is owned by K21, because `pack/` holds `pack.py`. `model/language/` has no README to update.
- No relayed user request was shown to this planner: nothing outside the brief was acted on.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11), [K18](#k18) | 2 of 2 |
| 4 | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 4 of 4 |
| 5 | [K16](#k16), [K21](#k21) | 2 of 2 |
| 6 | [K17](#k17), [K19](#k19) | 2 of 2 |
| 7 | [K20](#k20) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the hook models: pack hook data and hook contract | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the rules.hooks configuration section | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the hook errors, the event reader and the hook-set file | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K04](#k04) Tests of the format-edited hook | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Tests of the check-touched hook, its worktree reader and its fix rounds | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Tests of the hook flow: dispatch, list, unknown hook, fail open, exit codes | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Tests of the hscaffold hook command | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K08](#k08) Tests of the Python and TypeScript packs' hook sets | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 2 | [K09](#k09) Hook models: pack hook data and hook contract | 🐍 implementer | [K01](#k01) | [K11](#k11), [K18](#k18) |
| 2 | [K10](#k10) rules.hooks configuration section | 🐍 implementer | [K02](#k02) | [K11](#k11), [K18](#k18) |
| 3 | [K11](#k11) Rules module: hook errors, Hook base, event reader and hook-set file | 🐍 implementer | [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19) |
| 3 | [K18](#k18) READMEs of model/rule and model/config | 📝 doc-writer | [K09](#k09), [K10](#k10) | none |
| 4 | [K12](#k12) Python pack hook set as pack data | 🐍 implementer | [K08](#k08), [K11](#k11) | [K21](#k21) |
| 4 | [K13](#k13) TypeScript pack hook set as pack data | 🐍 implementer | [K08](#k08), [K11](#k11) | [K21](#k21) |
| 4 | [K14](#k14) Format-edited hook in module/rule/hook/format | 🐍 implementer | [K04](#k04), [K11](#k11) | [K16](#k16), [K19](#k19) |
| 4 | [K15](#k15) Check-touched hook: worker change, fix rounds and layer checks | 🐍 implementer | [K05](#k05), [K11](#k11) | [K16](#k16), [K19](#k19) |
| 5 | [K16](#k16) Hook flow: dispatch, settings, fail open and exit codes | 🐍 implementer | [K06](#k06), [K14](#k14), [K15](#k15) | [K17](#k17), [K19](#k19) |
| 5 | [K21](#k21) READMEs of the Python and TypeScript packs and of pack/ | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 6 | [K17](#k17) hscaffold hook command and its registration | 🐍 implementer | [K07](#k07), [K16](#k16) | [K20](#k20) |
| 6 | [K19](#k19) README of module/rule for the hooks | 📝 doc-writer | [K11](#k11), [K14](#k14), [K15](#k15), [K16](#k16) | none |
| 7 | [K20](#k20) README of command for hscaffold hook | 📝 doc-writer | [K17](#k17) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the hook models: pack hook data and hook contract"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the rules.hooks configuration section"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the hook errors, the event reader and the hook-set file"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the format-edited hook"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the check-touched hook, its worktree reader and its fix rounds"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the hook flow: dispatch, list, unknown hook, fail open, exit codes"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the hscaffold hook command"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the Python and TypeScript packs' hook sets"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Hook models: pack hook data and hook contract"]:::implementer
    K10["K10 · 🐍 implementer<br/>rules.hooks configuration section"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Rules module: hook errors, Hook base, event reader and hook-set file"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of model/rule and model/config"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Python pack hook set as pack data"]:::implementer
    K13["K13 · 🐍 implementer<br/>TypeScript pack hook set as pack data"]:::implementer
    K14["K14 · 🐍 implementer<br/>Format-edited hook in module/rule/hook/format"]:::implementer
    K15["K15 · 🐍 implementer<br/>Check-touched hook: worker change, fix rounds and layer checks"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Hook flow: dispatch, settings, fail open and exit codes"]:::implementer
    K21["K21 · 📝 doc-writer<br/>READMEs of the Python and TypeScript packs and of pack/"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K17["K17 · 🐍 implementer<br/>hscaffold hook command and its registration"]:::implementer
    K19["K19 · 📝 doc-writer<br/>README of module/rule for the hooks"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K20["K20 · 📝 doc-writer<br/>README of command for hscaffold hook"]:::doc_writer
  end
  K01 --> K09
  K02 --> K10
  K03 --> K11
  K09 --> K11
  K10 --> K11
  K09 --> K18
  K10 --> K18
  K08 --> K12
  K11 --> K12
  K08 --> K13
  K11 --> K13
  K04 --> K14
  K11 --> K14
  K05 --> K15
  K11 --> K15
  K06 --> K16
  K14 --> K16
  K15 --> K16
  K12 --> K21
  K13 --> K21
  K07 --> K17
  K16 --> K17
  K11 --> K19
  K14 --> K19
  K15 --> K19
  K16 --> K19
  K17 --> K20
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the hook models: pack hook data and hook contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/language/pack/hook/formatter/test_formatter.py`
- `tests/model/language/pack/hook/check/test_check.py`
- `tests/model/language/pack/hook/set/test_set.py`
- `tests/model/rule/hook/test_enums.py`
- `tests/model/rule/hook/event/test_event.py`
- `tests/model/rule/hook/decision/test_decision.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the six files. `uv run pytest tests/convention -n 2` passes. `uv run pytest <the six files> -n 2` fails only with ImportError or ModuleNotFoundError on the modules of the pinned interface.

**Brief:**

Write the tests of the new Pydantic models, before they exist.

Models to test:
- The language packs' hook data: `HookFormatter`, `HookCheck` and `HookSet` in `hscaffold.model.language.pack.hook`.
- The hook contract of I-T13-01: `HookName`, `HookVerdict`, `HookEvent` and `HookDecision` in `hscaffold.model.rule.hook`.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): the section 'Commands and configuration' describes the pack data as name, a pattern on the path, the command with {file} or {files}, and the files it needs.
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): HookEvent and HookDecision.
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).
- Repository layout: docs/specs/03-technical/repository-layout.md.

Follow AGENT.md, section Tests:
- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.
- `test_enums.py` holds one `TestEnums` class.
- Assert the specific `SE` exception, use `pytest.mark.parametrize`, and no mocks.
- Name tests as sentences, and use no `__init__.py`.

Keys are kebab-case (D38): `cost-class` and `agent-id` round-trip through `model_dump(by_alias=True)` and `model_validate`, and the snake_case names are accepted too. Model the style on `tests/model/language/pack/toolchain/` and on `tests/model/config/rule/test_config.py`.

The tests fail only because the modules do not exist yet.

Interface (the tests and the code meet on it): Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).

Shape of every model:
- Pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
- Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field> that raises its own exception.
- Exceptions are built as SE*(cause: str, action: str).

1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)
- name: str. Stripped and not empty, else SEHookFormatterInvalidName.
- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.
- command: List[str]. A non-empty list of non-empty strings, at least one item holding "{file}", else SEHookFormatterInvalidCommand.
- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.
- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.

2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)
- name: str. Stripped and not empty, else SEHookCheckInvalidName.
- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.
- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly "{files}" is later replaced by the matched paths. A command without it runs once as it is.
- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.
- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, "heavy" or "light". None becomes light. Anything else raises SEHookCheckInvalidCostClass.
- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.

3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)
- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.
- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.
- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.
- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.

Package hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.

4) hscaffold.model.rule.hook.enums
- HookName(StrEnum): CHECK_TOUCHED = "check-touched", FORMAT_EDITED = "format-edited".
- HookVerdict(StrEnum): ALLOW = "allow", REFUSE = "refuse", REPORT = "report".
- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.

5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)
- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.
- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.
- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.
- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.
- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.
- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.

6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)
- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.
- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.
- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.

SEInvalidModelException is imported from hscaffold.exception.

### <a id="k02"></a>K02: Tests of the rules.hooks configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/config/rule/hook/test_config.py`
- `tests/model/config/rule/test_config.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/config/rule -n 2` fails only on the imports, or on the missing `hooks` field of the pinned interface.

**Brief:**

Write the tests of the new `rules.hooks` section of `harness.yaml`, before it exists:
- `RuleHooksConfig`, with the keys `format`, `check` and `max-fix-rounds`.
- The new `hooks` field of `RulesConfig`.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): the keys `rules.hooks.format` and `rules.hooks.check` default to true, and `rules.hooks.max-fix-rounds` defaults to 2.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md): the hooks are switched on and off by these keys.

What to write:
- In `tests/model/config/rule/hook/test_config.py`, a `TestRuleHooksConfig` class with the six model tests of AGENT.md (Tests). Cover a bool refused for `max-fix-rounds`, the bounds 0 and 10 accepted, -1 and 11 refused, and a string refused for `format` and `check`.
- In the existing `tests/model/config/rule/test_config.py`, extend `TestRulesConfig`:
  - the default `hooks` is `RuleHooksConfig()`;
  - a mapping under `hooks` is read;
  - None becomes the default;
  - a value that is not a mapping raises `SERulesConfigInvalidHooks`;
  - the round trip keeps `hooks` and its kebab-case keys.
- Keep every existing test passing as written, adapting only the assertions on the full set of defaults or keys that the new field changes.

Assert the specific exceptions. Use no mocks and no `__init__.py`.

Interface (the tests and the code meet on it): 1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)
HarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.
- SECTION: ClassVar[str] = "rules.hooks"
- FIX_ROUNDS_MIN: ClassVar[int] = 0
- FIX_ROUNDS_MAX: ClassVar[int] = 10
- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.
- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.
- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.
- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode="before".
- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.

2) hscaffold.model.config.rule.config.RulesConfig gains one field:
- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.
- Its validator validate_hooks (mode="before"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.
- The other fields of RulesConfig are unchanged.

3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.

The field is `fix_rounds` in Python and `max-fix-rounds` in harness.yaml; its bounds are `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` and its exception `SERuleHooksConfigInvalidFixRounds`.

### <a id="k03"></a>K03: Tests of the hook errors, the event reader and the hook-set file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/event/test_reader.py`
- `tests/module/rule/hook/set/test_file.py`
- `tests/module/rule/exception/test_hook_errors.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the three files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/event tests/module/rule/hook/set tests/module/rule/exception -n 2` fails only with ImportError on the modules of the pinned interface.

**Brief:**

Write the tests of the base of the rules module's hooks, before it exists.

What to cover:
- `HookEventReader` turns the JSON an AI tool sends on stdin into a `HookEvent`:
  - Claude Code's PostToolUse shape `{"cwd": ..., "hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": ...}}`;
  - the SubagentStop shape with `agent_id`;
  - an absolute file path inside cwd made relative and POSIX, including a Windows-style path built with `Path` on the current system;
  - a path outside cwd giving no path;
  - broken JSON, a JSON list and a missing cwd raising `SEHookEventUnreadableError`.
- `HookSetFile` loads a `hook-set.yaml`:
  - a valid file written in `tmp_path`;
  - a missing file, bad YAML, a list at the top and an invalid formatter each raising `SEHookSetUnreadableError`, with a cause that names the file.
- `of_pack` returns None for a stand-in pack class whose module folder has no `hook/hook-set.yaml`. Define that class in the test file and write it to `tmp_path`, or use a class of an existing module with no hook folder, such as `hscaffold.pack.pack.LanguagePack` itself.
- `installed()` with a stand-in `Registry` built on a real `EntryPointScanner` substitute: skip that case if it needs mocks. At least check that `installed()` on the real registry returns a list of `HookSet`.
- The four error classes carry their exit codes: `SEHookUnknownError.EXIT_CODE == ExitCode.USAGE`, and the others carry `ExitCode.FAILURE`.

Specifications:
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): `read_event`, `SEHookUnknown`, `SEHookEventUnreadable`.
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): error flow 1a.
- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): paths behave the same on Windows, macOS and Linux.

Follow AGENT.md, section Tests: one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`.

Interface (the tests and the code meet on it): 1) hscaffold.module.rule.exception, file hook_errors.py
One family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).
- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.
- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.
- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.
- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.
SEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.

2) hscaffold.module.rule.hook.hook.Hook(ABC)
The base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).
- NAME: ClassVar[HookName]
- __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
Imports:
- HookName: hscaffold.model.rule.hook.enums
- HookEvent: hscaffold.model.rule.hook.event.event
- HookDecision: hscaffold.model.rule.hook.decision.decision
- RuleHooksConfig: hscaffold.model.config.rule.hook.config

3) hscaffold.module.rule.hook.event.reader.HookEventReader
- __init__(self, logger: Optional[Logger] = None) -> None
- read(self, name: HookName, raw: str, tool: str) -> HookEvent
  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.
  - cwd must be a non-empty string.
  - paths: the edited file, made relative to cwd and written in POSIX form ("src/app.py"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].
  - agent_id is kept when it is a non-empty string, else None.
  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).
  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.

4) hscaffold.module.rule.hook.set.file.HookSetFile
- FOLDER: ClassVar[str] = "hook"
- FILE_NAME: ClassVar[str] = "hook-set.yaml"
- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().
- load(self, path: Path) -> HookSet
  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.
  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.
- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]
  - Reads &lt;folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.
  - Returns None when there is no such file.
  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.
- installed(self) -> List[HookSet]
  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.
  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.

### <a id="k04"></a>K04: Tests of the format-edited hook

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/format/test_edited.py`
- `tests/module/rule/hook/format/helpers.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/format -n 2` fails only with ImportError on the modules of the pinned interface.

**Brief:**

Write the tests of `FormatEditedHook`, the format step of UC-F7-04, before it exists. Use the ticket's test folder `tests/module/rule/hook/format/`.

Working material:
- Use real processes, never mocks. In `helpers.py`, write small fake formatter scripts into `tmp_path` and run them with `sys.executable`, so the tests run the same on Windows, macOS and Linux (NFR-PLAT-01, AC 7):
  - one that rewrites the file it is given;
  - one that fails with a message and exit 1;
  - one that sleeps.
- Build the `HookSet` and `HookFormatter` models directly and pass them as `sets=[...]`.
- Build the `HookEvent` directly, with `cwd=str(tmp_path)` and relative `paths`.

Cases, each an acceptance criterion of TICKET.md:
1. The matching formatter formats only the edited file. A second file it would also change stays as it was.
2. A second set's formatter is used for a path only it matches, such as a `.ts` file next to a Python set.
3. A formatter whose executable does not exist, for example `["hscaffold-no-such-tool", "{file}"]`, gives verdict ALLOW and a message that holds the tool's name.
4. A path no formatter matches, such as `README.md`, gives ALLOW, no message, and the file unchanged.
5. A formatter that fails gives ALLOW and a message holding its output, and the file's bytes are exactly as before, even when the failing script wrote to it first.

Also cover:
- A missing `needs` file gives ALLOW and a message naming the file (BR-F7-03).
- `settings=RuleHooksConfig(format=False)` runs nothing.
- An empty `paths` gives ALLOW with no message.
- A path to a file that does not exist gives ALLOW with no message.
- Timeout: optional. If you test it, lower `TIMEOUT_S` with a subclass defined in `helpers.py`. Assert ALLOW and the file unchanged.

Assert substrings of the messages, never their full text.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 1 to 3, flows 2a, 3a and 3b.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), AC 2.

Use one `TestFormatEditedHook` class.

Interface (the tests and the code meet on it): hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)
Hook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.

Attributes:
- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED
- TIMEOUT_S: ClassVar[int] = 120
- TAIL_LINES: ClassVar[int] = 20

Methods:
- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision

The verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:
- settings.format is False, or event.paths is empty: no message, nothing run.
- Each path of event.paths is relative to root = Path(event.cwd).
- A file that does not exist is skipped with no message.
- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).
- A needs path missing under root gives the message "&lt;formatter name> skipped: &lt;need> is missing, &lt;path> was not formatted." and nothing runs.
- Otherwise the formatter's command runs, with each "{file}" in an item replaced by the path, in root:
  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();
  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);
  - the result is read from command.result (FixedCommandResult with exit_code and output).
- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives "&lt;argv[0]> is not installed, &lt;path> was not formatted."
- A timeout gives "&lt;formatter name> timed out after &lt;TIMEOUT_S> s on &lt;path>." and the file's bytes are restored.
- A non-zero exit gives one message, "&lt;formatter name> failed on &lt;path>:" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.
- Exit 0 gives no message (logged at INFO).

Models used:
- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.
- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.
- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.
- HookName and HookVerdict: hscaffold.model.rule.hook.enums.
- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.

### <a id="k05"></a>K05: Tests of the check-touched hook, its worktree reader and its fix rounds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/check/test_change.py`
- `tests/module/rule/hook/check/test_round.py`
- `tests/module/rule/hook/check/test_touched.py`
- `tests/module/rule/hook/check/helpers.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on the four files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/check -n 2` fails only with ImportError on the modules of the pinned interface.

**Brief:**

Write the tests of the check step of UC-F7-04, before it exists:
- `WorkerChange` reads a worker's linked worktree and the files it changed.
- `FixRound` counts how often a worker was sent back.
- `CheckTouchedHook` runs the checks of the layers the change touched, and sends the failures back at most `max-fix-rounds` times.

Working material:
- Use real Git, never mocks. In `helpers.py`, build a repository in `tmp_path`:
  - `git init`, a commit with a local `user.name` and `user.email` set through `-c`, so no global configuration is needed;
  - a linked worktree made with `git worktree add --detach`;
  - fake check scripts run with `sys.executable`: one that passes, and one that prints a failure and exits 1.
- Skip the tests when `shutil.which("git")` is None.

Cases:
- `WorkerChange.worktree`:
  - gives `(top, git_dir)` inside a linked worktree;
  - gives None in the main checkout and in a folder outside Git.
- `changed_paths`:
  - lists a modified file and an untracked file, in sorted POSIX form;
  - leaves out a deleted file.
- `FixRound`:
  - `count` is 0 at first, and stays 0 for an unreadable file;
  - `advance` returns 1, then 2;
  - `reset` brings it back to 0.
- `CheckTouchedHook`:
  - A change made only of Markdown runs no command and gives ALLOW. Use a check whose script would fail if run (UC AC 4).
  - A failing check gives REPORT, with its message and `FIX_MESSAGE`, the first two times. The third time it gives ALLOW with the 'still failing' message: after two rounds the worker is let go (TICKET AC 6).
  - `fix_rounds=0` lets the worker go at once.
  - A passing run resets the counter.
  - A check with a missing executable is a note, never a failure, so the verdict is ALLOW (BR-F7-03).
  - A HEAVY check is not run, and is noted as left to the verifier.
  - A missing `needs` file is noted.
  - `settings.check=False` runs nothing.
  - An event whose cwd is the main checkout gives ALLOW with no message.
  - An item `{files}` is replaced by the matched paths only. Have the passing script write its arguments to a file, and assert on them.

Assert substrings of the messages.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 4 to 8, flows 5a, 6a, 6b and 6c.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): check-touched.
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): the REPORT decision.

Use one `Test<Subject>` class per file.

Interface (the tests and the code meet on it): 1) hscaffold.module.rule.hook.check.change.WorkerChange
- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().
- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]
  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.
  - Returns None in a main checkout and outside Git.
  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.
- async changed_paths(self, top: Path) -> List[str]
  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).

2) hscaffold.module.rule.hook.check.round.FixRound
- FILE_NAME: ClassVar[str] = "hscaffold-check-touched-rounds"
- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None
- count(self) -> int. Returns 0 when the file is missing or unreadable.
- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.
- reset(self) -> None. Removes the file, missing_ok.

3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)
Hook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.

Attributes:
- NAME = HookName.CHECK_TOUCHED
- TIMEOUT_S: ClassVar[int] = 300
- TAIL_LINES: ClassVar[int] = 20
- FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."

Methods:
- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision

Behaviour:
- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.
- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.
- A needs path missing under top: note "&lt;check name> skipped: &lt;need> is missing.", not run.
- cost_class == CostClass.HEAVY: note "&lt;check name> left to the verifier: no heavy-work slot for hooks.", not run.
- Otherwise the command runs, with an item exactly "{files}" replaced by the matched paths, in top:
  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();
  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);
  - the result is read from command.result.
- SEFixedCommandUnstartable: note "&lt;argv[0]> is not installed, &lt;check name> was not run." This is never a failure.
- A timeout: note "&lt;check name> timed out after &lt;TIMEOUT_S> s."
- A non-zero exit: failure "&lt;check name> failed:" then a newline and the last TAIL_LINES lines of the output.

Verdict:
- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.
- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then "Checks still failing (&lt;names joined by ', '>): the verifier will report them."
- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.

Models used:
- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.
- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.
- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.

### <a id="k06"></a>K06: Tests of the hook flow: dispatch, list, unknown hook, fail open, exit codes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/test_flow.py`
- `tests/module/rule/hook/stand_in_hook.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/test_flow.py -n 2` fails only with ImportError on the modules of the pinned interface.

**Brief:**

Write the tests of `HookFlow`, before it exists. `HookFlow` is the module `hscaffold hook <name>` calls.

In `stand_in_hook.py`, write a `StandInHook(Hook)` whose NAME and returned `HookDecision` are given to its constructor, and which records the event and settings it received.

Use `io.StringIO` for `source`, `out` and `err`, and a `tmp_path` cwd in the JSON event. Use no mocks.

Cases:
- `names()` is `["check-touched", "format-edited"]` with the default hooks.
- `--list`: `answer(None, True, "claude", "local")` writes one line per hook, with the name and `rules`, and returns `ExitCode.SUCCESS`.
- An unknown name, and a None name without `--list`, raise `SEHookUnknownError`. Its cause lists both known hooks, and its exit code is 2 (REQ-T13-01, AC 5).
- An unreadable event (broken JSON) returns SUCCESS and runs no hook, so the hooks fail open (REQ-T13-02, AC 3).
- An ALLOW decision returns SUCCESS and writes each message to `err`.
- A REPORT decision returns `ExitCode.USAGE` (2) and writes its messages to `err`.
- A REFUSE decision returns 2.
- With no `harness.yaml` in cwd, the hook gets the default `RuleHooksConfig()`.
- With a `harness.yaml` that sets `rules.hooks.max-fix-rounds: 1`, the hook gets 1. Write a minimal valid `harness.yaml`, as in the existing rules tests under `tests/module/rule/`.
- With an invalid `harness.yaml`, the hook gets the defaults and the flow returns SUCCESS.
- With `modules.rules: false`, no hook runs and the flow returns SUCCESS.

Specifications:
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): AC 4 and 5.
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 2 and 3.
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): flow 1a.

Use one `TestHookFlow` class.

Interface (the tests and the code meet on it): hscaffold.module.rule.hook.flow.HookFlow

Attributes:
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- MODULE: ClassVar[str] = "rules"

Methods:
- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None
  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.
- names(self) -> List[str]. The sorted names of the hooks: ["check-touched", "format-edited"] by default.
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode

Behaviour of answer, in order:
- show_list: writes one line per hook, "&lt;name>  &lt;MODULE>", to out, reads nothing, and returns ExitCode.SUCCESS.
- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.
- Otherwise:
  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).
  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).
  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):
     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;
     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;
     - config.rules is None: RuleHooksConfig();
     - else config.rules.hooks.
  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.
  5. Each message of decision.messages is written to err, followed by "\n".
  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.

Types used:
- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.
- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.
- FormatEditedHook: hscaffold.module.rule.hook.format.edited.
- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.
- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.
- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.
- HookName and HookVerdict: hscaffold.model.rule.hook.enums.
- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.
- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.
- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.

### <a id="k07"></a>K07: Tests of the hscaffold hook command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/command/hook/test_hook.py`
- `tests/command/test_hscaffold.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/command/hook -n 2` fails only with ImportError on hscaffold.command.hook.hook. The tests of `tests/command/test_hscaffold.py` that existed before still pass.

**Brief:**

Write the tests of `HookCommand`, before it exists. `HookCommand` is the command class of `hscaffold hook <name>` (Q10's proposed name). Typer is only in `command/`, and the command holds no logic.

What to write:
- In `tests/command/hook/test_hook.py`, invoke the application of `HscaffoldCommand().application()` with Typer's `CliRunner`, as `tests/command/rule/test_rule.py` does, with the same plain-text environment.
- In `tests/command/test_hscaffold.py`, add an assertion that `hook` is a registered command. Keep every existing test.

Cases:
- `HookCommand.NAME == "hook"`, and the command appears in the help of `hscaffold --help`.
- `hscaffold hook --list` exits 0 and prints `format-edited` and `check-touched`.
- `hscaffold hook no-such-hook` exits 2 and names the known hooks (REQ-T13-01, AC 5).
- `hscaffold hook format-edited` exits 0:
  - when given broken JSON on stdin (fail open, REQ-T13-02, AC 3);
  - when given a PostToolUse event for a Markdown file in a `tmp_path` cwd, which no formatter matches (UC-F7-04, flow 2a).
- `hscaffold hook check-touched` exits 0 with an event whose cwd is a folder outside Git.
- `--tool` and `--mode` are accepted.

Do not depend on uv, ruff or pnpm being installed. Use no mocks.

Specifications:
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md).
- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): no shell script.

Interface (the tests and the code meet on it): 1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)
LifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.

Attributes:
- NAME: ClassVar[str] = "hook"
- HELP: ClassVar[str] = "Run a hook of the catalogue, with the AI tool's event on the standard input."
- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]

Methods:
- __init__(self, logger: Optional[Logger] = None) -> None
- callback(self) -> Callable[..., None]. Returns self.hook.
- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option("--list", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option("--tool", help=HookCommand.TOOL_HELP)] = "claude", mode: Annotated[str, typer.Option("--mode", help=HookCommand.MODE_HELP)] = "local") -> None
  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).

2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).

3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow
- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.
- names(self) -> List[str]. Returns ["check-touched", "format-edited"].
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode
  - show_list: one line per hook, "&lt;name>  rules", on stdout, and SUCCESS.
  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.
  - An unreadable event: SUCCESS.
  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).
  - format-edited always gives ALLOW.
  - check-touched outside a linked Git worktree gives ALLOW.

### <a id="k08"></a>K08: Tests of the Python and TypeScript packs' hook sets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/pack/python/hook/test_set.py`
- `tests/pack/typescript/hook/test_set.py`

**Done when:** `uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/pack/python/hook tests/pack/typescript/hook -n 2` fails only with ImportError on the modules of the pinned interface, or because the YAML files are missing.

**Brief:**

Write the tests of the hook set each language pack declares as pack data, before the YAML files exist. The ticket's test folders are `tests/pack/python/hook/` and `tests/pack/typescript/hook/`.

Each file loads its pack's set with `HookSetFile().of_pack(PythonPack)` or `HookSetFile().of_pack(TypeScriptPack)`, and checks:
- the pack id;
- the formatter: its name, its pattern matching the pack's files and not the others, and its command, which holds `{file}` once, so that only the edited file is formatted (TICKET AC 1 and 2);
- the formatter's `needs`;
- the checks: their names, commands and cost classes exactly as in the pinned interface.

Pattern cases:
- Python: `src/app.py` and `tests/test_app.py` match, and `README.md` and `src/app.ts` do not.
- TypeScript: `src/app.ts`, `src/App.vue` and `src/a.tsx` match, and `main.py` and `notes.md` do not.
- The `pytest collect` pattern matches only paths under a `tests/` folder.

End to end: add one test per pack that runs `FormatEditedHook(sets=[the set])` on a `tmp_path` project and asserts that only the edited file changed.
- Python: a `pyproject.toml`, a badly formatted `a.py` and `b.py`. Guard the test with `pytest.mark.skipif` when `shutil.which("uv")` or `shutil.which("ruff")` is None.
- TypeScript: mark it skipped unless `pnpm` is on the PATH and `node_modules/.bin/prettier` can be prepared. Keeping it as a skip is acceptable.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data, main flow 2 and 3.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).

Use one `Test<Subject>` class per file, no mocks, no `__init__.py`.

Interface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:
- HookSetFile has FOLDER = "hook" and FILE_NAME = "hook-set.yaml".
- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads &lt;folder of the pack's module>/hook/hook-set.yaml.
- load(path: Path) -> HookSet raises SEHookSetUnreadableError.
- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:
  - pack: str;
  - formatters: List[HookFormatter], each with name, pattern, command and needs;
  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).
- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.
- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with "{file}" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().

File src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.
- formatters:
  - name "ruff format", pattern '\.py$', command [uv, run, ruff, format, "{file}"], needs [pyproject.toml]
- checks, in this order:
  - name "ruff check", pattern '\.py$', command [uv, run, ruff, check, "{files}"], needs [pyproject.toml], cost-class light
  - name "ruff format check", pattern '\.py$', command [uv, run, ruff, format, --check, "{files}"], needs [pyproject.toml], cost-class light
  - name "mypy", pattern '\.py$', command [uv, run, mypy, "{files}"], needs [pyproject.toml], cost-class heavy
  - name "pytest collect", pattern '(^|/)tests/.+\.py$', command [uv, run, pytest, --collect-only, -q, "{files}"], needs [pyproject.toml], cost-class heavy

File src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.
- formatters:
  - name "prettier", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, "{file}"], needs [package.json, node_modules/.bin/prettier]
- checks, in this order:
  - name "eslint", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, "{files}"], needs [package.json], cost-class light
  - name "prettier check", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, "{files}"], needs [package.json, node_modules/.bin/prettier], cost-class light
  - name "typecheck", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.

### <a id="k09"></a>K09: Hook models: pack hook data and hook contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/language/pack/hook/__init__.py`
- `src/hscaffold/model/language/pack/hook/formatter/__init__.py`
- `src/hscaffold/model/language/pack/hook/formatter/formatter.py`
- `src/hscaffold/model/language/pack/hook/formatter/exception/__init__.py`
- `src/hscaffold/model/language/pack/hook/formatter/exception/hook_formatter_exceptions.py`
- `src/hscaffold/model/language/pack/hook/check/__init__.py`
- `src/hscaffold/model/language/pack/hook/check/check.py`
- `src/hscaffold/model/language/pack/hook/check/exception/__init__.py`
- `src/hscaffold/model/language/pack/hook/check/exception/hook_check_exceptions.py`
- `src/hscaffold/model/language/pack/hook/set/__init__.py`
- `src/hscaffold/model/language/pack/hook/set/set.py`
- `src/hscaffold/model/language/pack/hook/set/exception/__init__.py`
- `src/hscaffold/model/language/pack/hook/set/exception/hook_set_exceptions.py`
- `src/hscaffold/model/rule/hook/__init__.py`
- `src/hscaffold/model/rule/hook/enums.py`
- `src/hscaffold/model/rule/hook/event/__init__.py`
- `src/hscaffold/model/rule/hook/event/event.py`
- `src/hscaffold/model/rule/hook/event/exception/__init__.py`
- `src/hscaffold/model/rule/hook/event/exception/hook_event_exceptions.py`
- `src/hscaffold/model/rule/hook/decision/__init__.py`
- `src/hscaffold/model/rule/hook/decision/decision.py`
- `src/hscaffold/model/rule/hook/decision/exception/__init__.py`
- `src/hscaffold/model/rule/hook/decision/exception/hook_decision_exceptions.py`

**Done when:** `uv run pytest tests/model/language/pack/hook tests/model/rule/hook -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement the Pydantic models of the pinned interface, so that the tests of K01 pass unchanged:
- the pack hook data (UC-F7-04, 'Commands and configuration': name, a pattern on the path, the command with {file} or {files}, the files it needs);
- the hook contract of I-T13-01: `HookEvent`, `HookDecision` and the enums.

Model them on `src/hscaffold/model/language/pack/toolchain/command/command.py`, for the validators and messages, and on `src/hscaffold/model/fixed/command/result/result.py`, for the kebab-case alias config (D38).

Rules (AGENT.md: Pydantic models, Exceptions, Docstrings, File shape):
- Every field has `Field(description=...)` and a `validate_<field>` with mode="before", without `@classmethod`.
- Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first line ending with `# noqa: E501`.
- Models never log, and import only `hscaffold.model` and `hscaffold.exception` (D37).
- One class per file. Exceptions are grouped in `<model>_exceptions.py`, the base first, and re-exported in a sorted `__all__`.
- Google docstrings, with every field under `Attributes:`. Use `List` and `Optional` from `typing`.

Specifications:
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md
- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md
- Repository layout: docs/specs/03-technical/repository-layout.md

Interface (the tests and the code meet on it): Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).

Shape of every model:
- Pydantic BaseModel with model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).
- Every field has a Field(description=...) and a @field_validator(mode="before") named validate_&lt;field> that raises its own exception.
- Exceptions are built as SE*(cause: str, action: str).

1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)
- name: str. Stripped and not empty, else SEHookFormatterInvalidName.
- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.
- command: List[str]. A non-empty list of non-empty strings, at least one item holding "{file}", else SEHookFormatterInvalidCommand.
- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.
- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.

2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)
- name: str. Stripped and not empty, else SEHookCheckInvalidName.
- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.
- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly "{files}" is later replaced by the matched paths. A command without it runs once as it is.
- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.
- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, "heavy" or "light". None becomes light. Anything else raises SEHookCheckInvalidCostClass.
- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.

3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)
- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.
- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.
- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.
- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.

Package hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.

4) hscaffold.model.rule.hook.enums
- HookName(StrEnum): CHECK_TOUCHED = "check-touched", FORMAT_EDITED = "format-edited".
- HookVerdict(StrEnum): ALLOW = "allow", REFUSE = "refuse", REPORT = "report".
- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.

5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)
- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.
- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.
- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.
- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.
- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.
- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.

6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)
- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.
- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.
- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.

SEInvalidModelException is imported from hscaffold.exception.

### <a id="k10"></a>K10: rules.hooks configuration section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/config/rule/hook/__init__.py`
- `src/hscaffold/model/config/rule/hook/config.py`
- `src/hscaffold/model/config/rule/hook/exception/__init__.py`
- `src/hscaffold/model/config/rule/hook/exception/rule_hooks_config_exceptions.py`
- `src/hscaffold/model/config/rule/config.py`
- `src/hscaffold/model/config/rule/exception/__init__.py`
- `src/hscaffold/model/config/rule/exception/rules_config_exceptions.py`

**Done when:** `uv run pytest tests/model/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/config` and `uv run mypy src/hscaffold` pass.

**Brief:**

Add the `rules.hooks` section of `harness.yaml`, so that the tests of K02 pass unchanged:
- `RuleHooksConfig`, with `format`, `check` and `max-fix-rounds`, defaults true, true and 2;
- the `hooks` field of `RulesConfig`.

The keys and defaults are Proposed in UC-F7-04 and BR-F7-03, and taken as written by TICKET.md:
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md

Model the new section exactly on `src/hscaffold/model/config/rule/config.py`:
- subclass `HarnessSection`;
- None becomes the default;
- reject a bool where an int is expected;
- bounds as `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` ClassVars;
- one exception per field, grouped in `rule_hooks_config_exceptions.py` and re-exported in a sorted `__all__`.

Add `SERulesConfigInvalidHooks` to `rules_config_exceptions.py` and to its package `__init__`.

Follow AGENT.md: Pydantic models, Exceptions and Docstrings (every attribute and constant under `Attributes:`). Models never log (D37).

Interface (the tests and the code meet on it): 1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)
HarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.
- SECTION: ClassVar[str] = "rules.hooks"
- FIX_ROUNDS_MIN: ClassVar[int] = 0
- FIX_ROUNDS_MAX: ClassVar[int] = 10
- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.
- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.
- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.
- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode="before".
- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.

2) hscaffold.model.config.rule.config.RulesConfig gains one field:
- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.
- Its validator validate_hooks (mode="before"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.
- The other fields of RulesConfig are unchanged.

3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.

The Python field is `fix_rounds`, with an explicit alias `max-fix-rounds` (`Field(alias="max-fix-rounds")`), so harness.yaml keeps the key UC-F7-04 names while the bounds `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` pass the unit-names rule, which reads a leading `MAX_` as a misplaced bound. Never change a convention scanner (tests/convention/): a rule a scanner refuses is met by the design.

### <a id="k11"></a>K11: Rules module: hook errors, Hook base, event reader and hook-set file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09), [K10](#k10) | [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/exception/hook_errors.py`
- `src/hscaffold/module/rule/exception/__init__.py`
- `src/hscaffold/module/rule/hook/__init__.py`
- `src/hscaffold/module/rule/hook/hook.py`
- `src/hscaffold/module/rule/hook/event/__init__.py`
- `src/hscaffold/module/rule/hook/event/reader.py`
- `src/hscaffold/module/rule/hook/set/__init__.py`
- `src/hscaffold/module/rule/hook/set/file.py`

**Done when:** `uv run pytest tests/module/rule/hook/event tests/module/rule/hook/set tests/module/rule/exception -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement the base of the rules module's hooks, so that the tests of K03 pass unchanged:
- the `SEHook*Error` family;
- the abstract `Hook` class: one class per hook, each reading a `HookEvent` and returning a `HookDecision`, with no knowledge of the tool (I-T13-01);
- `HookEventReader`, which reads Claude Code's event shape. The adapters' own `read_event` comes later, and the wiring belongs to the adapters (REQ-T13-01).
- `HookSetFile`, which reads each language pack's `hook/hook-set.yaml` beside the pack's module, as the setup module reads a pack's `interview.yaml` (`src/hscaffold/module/setup/interview/catalog/fragment/file.py`). It finds the installed packs through `Registry` (I-T01-03).

Rules (AGENT.md):
- Classes that log store their own logger as their last argument.
- Log at ERROR just before each raise, with lazy arguments.
- Never log an event's values or a secret (REQ-T13-02, AC 5): log only keys, paths and counts.
- Open files with `encoding="utf-8"`, and use `yaml.safe_load`.
- Write messages as cause and action sentences: use the `exception-and-log-messages` skill.
- No module-level code, and a Google docstring with Args, Returns and Raises on every method.
- The error family subclasses `SEError`, like `rule_errors.py`, one family per file, re-exported in the sorted `__all__` of `module/rule/exception/__init__.py`.

Specifications:
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md (POSIX relative paths on every system)

Interface (the tests and the code meet on it): 1) hscaffold.module.rule.exception, file hook_errors.py
One family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).
- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.
- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.
- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.
- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.
SEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.

2) hscaffold.module.rule.hook.hook.Hook(ABC)
The base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).
- NAME: ClassVar[HookName]
- __init__(self, logger: Optional[Logger] = None) -> None
- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
Imports:
- HookName: hscaffold.model.rule.hook.enums
- HookEvent: hscaffold.model.rule.hook.event.event
- HookDecision: hscaffold.model.rule.hook.decision.decision
- RuleHooksConfig: hscaffold.model.config.rule.hook.config

3) hscaffold.module.rule.hook.event.reader.HookEventReader
- __init__(self, logger: Optional[Logger] = None) -> None
- read(self, name: HookName, raw: str, tool: str) -> HookEvent
  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.
  - cwd must be a non-empty string.
  - paths: the edited file, made relative to cwd and written in POSIX form ("src/app.py"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].
  - agent_id is kept when it is a non-empty string, else None.
  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).
  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.

4) hscaffold.module.rule.hook.set.file.HookSetFile
- FOLDER: ClassVar[str] = "hook"
- FILE_NAME: ClassVar[str] = "hook-set.yaml"
- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().
- load(self, path: Path) -> HookSet
  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.
  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.
- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]
  - Reads &lt;folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.
  - Returns None when there is no such file.
  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.
- installed(self) -> List[HookSet]
  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.
  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.

### <a id="k18"></a>K18: READMEs of model/rule and model/config

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/rule/README.md`
- `src/hscaffold/model/rule/.graphify/`
- `src/hscaffold/model/config/README.md`
- `src/hscaffold/model/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/config` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/model/rule/` and `src/hscaffold/model/config/` for the models this ticket adds, following the `readme` skill (`.claude/skills/readme/`, TKT-29).

What changed:
- In `model/rule`, the hook contract of I-T13-01: `HookName`, `HookVerdict`, `HookEvent` and `HookDecision` in `model/rule/hook/`. Also mention, as the pack data the rules module reads, `HookFormatter`, `HookCheck` and `HookSet` in `model/language/pack/hook/`.
- In `model/config`, the `rules.hooks` section (`format`, `check`, `max-fix-rounds`, default 2) in `model/config/rule/hook/`.

Update the prose of how it works, the Mermaid diagram and the layout tree. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Do not touch `src/hscaffold/model/README.md` or `src/hscaffold/README.md`: they are container READMEs that the run redraws.

Specifications:
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md

Write in plain British English, without em dashes.

### <a id="k12"></a>K12: Python pack hook set as pack data

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/pack/python/hook/hook-set.yaml`

**Done when:** `uv run pytest tests/pack/python -n 2` passes, including `tests/pack/python/hook/test_set.py`. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the Python pack's hook set: the data of its formatter and of its layer checks, read by the rules module. The pack declares its hooks as data, so a language is added by a pack and never by changing the engine (REQ-T02-01).

Write the YAML exactly as the pinned interface lists it, with kebab-case keys (D38), single-quoted regular expressions and the commands as lists, never one shell string.

Where the values come from:
- The commands are the pack's own toolchain commands (`PythonPack.TOOLCHAINS['default']`: uv, ruff, mypy, pytest) with `{file}` or `{files}` added.
- The cost classes follow `PythonPack.HEAVY_COMMANDS`.
- The formatter's `needs` follows the source project's `.claude/hooks/formatters.json`.

Add no Python file. Do not change `python.py`: its `hook_commands` stays as it is.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).

Interface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:
- HookSetFile has FOLDER = "hook" and FILE_NAME = "hook-set.yaml".
- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads &lt;folder of the pack's module>/hook/hook-set.yaml.
- load(path: Path) -> HookSet raises SEHookSetUnreadableError.
- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:
  - pack: str;
  - formatters: List[HookFormatter], each with name, pattern, command and needs;
  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).
- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.
- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with "{file}" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().

File src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.
- formatters:
  - name "ruff format", pattern '\.py$', command [uv, run, ruff, format, "{file}"], needs [pyproject.toml]
- checks, in this order:
  - name "ruff check", pattern '\.py$', command [uv, run, ruff, check, "{files}"], needs [pyproject.toml], cost-class light
  - name "ruff format check", pattern '\.py$', command [uv, run, ruff, format, --check, "{files}"], needs [pyproject.toml], cost-class light
  - name "mypy", pattern '\.py$', command [uv, run, mypy, "{files}"], needs [pyproject.toml], cost-class heavy
  - name "pytest collect", pattern '(^|/)tests/.+\.py$', command [uv, run, pytest, --collect-only, -q, "{files}"], needs [pyproject.toml], cost-class heavy

File src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.
- formatters:
  - name "prettier", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, "{file}"], needs [package.json, node_modules/.bin/prettier]
- checks, in this order:
  - name "eslint", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, "{files}"], needs [package.json], cost-class light
  - name "prettier check", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, "{files}"], needs [package.json, node_modules/.bin/prettier], cost-class light
  - name "typecheck", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light

### <a id="k13"></a>K13: TypeScript pack hook set as pack data

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/pack/typescript/hook/hook-set.yaml`

**Done when:** `uv run pytest tests/pack/typescript -n 2` passes, including `tests/pack/typescript/hook/test_set.py`. `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the TypeScript pack's hook set: the data of its formatter and of its layer checks, read by the rules module. The pack declares its hooks as data, so a language is added by a pack and never by changing the engine (REQ-T02-01).

Write the YAML exactly as the pinned interface lists it, with kebab-case keys (D38), single-quoted regular expressions and the commands as lists.

Where the values come from:
- The commands are the pack's own: Prettier and ESLint from `TypeScriptToolchain.hooks_of`, and `pnpm run typecheck` from `PNPM_COMMANDS`, with `{file}` or `{files}` added.
- The extensions are `TypeScriptToolchain.EXTENSIONS`.
- The cost classes follow `PNPM_COMMANDS`.
- The formatter's `needs` follows the source project's `.claude/hooks/formatters.json`.

Add no Python file. Do not change `toolchain.py` or `pack.py`.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data.
- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).
- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).

Interface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:
- HookSetFile has FOLDER = "hook" and FILE_NAME = "hook-set.yaml".
- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads &lt;folder of the pack's module>/hook/hook-set.yaml.
- load(path: Path) -> HookSet raises SEHookSetUnreadableError.
- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:
  - pack: str;
  - formatters: List[HookFormatter], each with name, pattern, command and needs;
  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).
- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.
- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with "{file}" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().

File src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.
- formatters:
  - name "ruff format", pattern '\.py$', command [uv, run, ruff, format, "{file}"], needs [pyproject.toml]
- checks, in this order:
  - name "ruff check", pattern '\.py$', command [uv, run, ruff, check, "{files}"], needs [pyproject.toml], cost-class light
  - name "ruff format check", pattern '\.py$', command [uv, run, ruff, format, --check, "{files}"], needs [pyproject.toml], cost-class light
  - name "mypy", pattern '\.py$', command [uv, run, mypy, "{files}"], needs [pyproject.toml], cost-class heavy
  - name "pytest collect", pattern '(^|/)tests/.+\.py$', command [uv, run, pytest, --collect-only, -q, "{files}"], needs [pyproject.toml], cost-class heavy

File src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.
- formatters:
  - name "prettier", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, "{file}"], needs [package.json, node_modules/.bin/prettier]
- checks, in this order:
  - name "eslint", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, "{files}"], needs [package.json], cost-class light
  - name "prettier check", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, "{files}"], needs [package.json, node_modules/.bin/prettier], cost-class light
  - name "typecheck", pattern '\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light

### <a id="k14"></a>K14: Format-edited hook in module/rule/hook/format

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K11](#k11) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/format/__init__.py`
- `src/hscaffold/module/rule/hook/format/edited.py`

**Done when:** `uv run pytest tests/module/rule/hook/format -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement `FormatEditedHook`, the format step of UC-F7-04, in the ticket's folder `src/hscaffold/module/rule/hook/format/`, so that the tests of K04 pass unchanged.

What it does:
- finds the first formatter of the packs' hook sets whose pattern matches the edited file;
- checks that the files it needs exist;
- runs it on that file only, through `FixedCommandFactory`: one `AsyncRunnable` per run, built only by its factory, an argument list and never a shell (AGENT.md, Lifecycle and factories);
- never fails: every outcome is ALLOW (BR-F7-03).

Keep the file's bytes before the run, and write them back when the formatter fails or times out (UC flow 3b: the file is left as it is).

Logging (AGENT.md, Logging):
- INFO for a file formatted;
- WARNING for a missing tool, a missing need, a failed formatter or a timeout;
- DEBUG for no match;
- lazy arguments, and never the formatter's output in a log line.

Use `asyncio.wait_for` for the time limit. `FixedCommand.close`, run by `execute`, kills the process.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 1 to 3, flows 2a, 3a and 3b, and the 120 s format limit.
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 2, 5 and 6.
- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md

Interface (the tests and the code meet on it): hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)
Hook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.

Attributes:
- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED
- TIMEOUT_S: ClassVar[int] = 120
- TAIL_LINES: ClassVar[int] = 20

Methods:
- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision

The verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:
- settings.format is False, or event.paths is empty: no message, nothing run.
- Each path of event.paths is relative to root = Path(event.cwd).
- A file that does not exist is skipped with no message.
- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).
- A needs path missing under root gives the message "&lt;formatter name> skipped: &lt;need> is missing, &lt;path> was not formatted." and nothing runs.
- Otherwise the formatter's command runs, with each "{file}" in an item replaced by the path, in root:
  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();
  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);
  - the result is read from command.result (FixedCommandResult with exit_code and output).
- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives "&lt;argv[0]> is not installed, &lt;path> was not formatted."
- A timeout gives "&lt;formatter name> timed out after &lt;TIMEOUT_S> s on &lt;path>." and the file's bytes are restored.
- A non-zero exit gives one message, "&lt;formatter name> failed on &lt;path>:" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.
- Exit 0 gives no message (logged at INFO).

Models used:
- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.
- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.
- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.
- HookName and HookVerdict: hscaffold.model.rule.hook.enums.
- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.

### <a id="k15"></a>K15: Check-touched hook: worker change, fix rounds and layer checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K11](#k11) | [K16](#k16), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/check/__init__.py`
- `src/hscaffold/module/rule/hook/check/change.py`
- `src/hscaffold/module/rule/hook/check/round.py`
- `src/hscaffold/module/rule/hook/check/touched.py`

**Done when:** `uv run pytest tests/module/rule/hook/check -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement the check step of UC-F7-04, so that the tests of K05 pass unchanged:
- `WorkerChange` finds the worker's linked worktree and the files it changed, through the orchestrator's `GitProcess`;
- `FixRound` counts the rounds in a file of the worker's git dir, as the source project's TKT-13 hook does;
- `CheckTouchedHook` runs, in the worker's own worktree and never a clean tree, the light layer checks of the packs' hook sets whose pattern matches a changed file. It returns the failures to the agent at most `rules.hooks.max-fix-rounds` times, then lets the worker go so that the verifier decides.

Rules:
- A missing tool or a missing need is a note, never a failure (BR-F7-03).
- A heavy check is not run and is noted as left to the verifier (flow 6b: hooks have no heavy-work slot yet).
- Run every command through `FixedCommandFactory`: one `AsyncRunnable` per run, built only by its factory, an argument list and never a shell.
- Bound each command with `asyncio.wait_for`.
- Log lazily: INFO for checks run, WARNING for notes and failures, DEBUG for decisions, and never a command's output.

Specifications:
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 4 to 8, flows 5a, 6a to 6d.
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 4, the 300 s limit of check-touched.
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md

Interface (the tests and the code meet on it): 1) hscaffold.module.rule.hook.check.change.WorkerChange
- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().
- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]
  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.
  - Returns None in a main checkout and outside Git.
  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.
- async changed_paths(self, top: Path) -> List[str]
  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).

2) hscaffold.module.rule.hook.check.round.FixRound
- FILE_NAME: ClassVar[str] = "hscaffold-check-touched-rounds"
- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None
- count(self) -> int. Returns 0 when the file is missing or unreadable.
- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.
- reset(self) -> None. Removes the file, missing_ok.

3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)
Hook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.

Attributes:
- NAME = HookName.CHECK_TOUCHED
- TIMEOUT_S: ClassVar[int] = 300
- TAIL_LINES: ClassVar[int] = 20
- FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."

Methods:
- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.
- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision

Behaviour:
- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.
- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.
- A needs path missing under top: note "&lt;check name> skipped: &lt;need> is missing.", not run.
- cost_class == CostClass.HEAVY: note "&lt;check name> left to the verifier: no heavy-work slot for hooks.", not run.
- Otherwise the command runs, with an item exactly "{files}" replaced by the matched paths, in top:
  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();
  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);
  - the result is read from command.result.
- SEFixedCommandUnstartable: note "&lt;argv[0]> is not installed, &lt;check name> was not run." This is never a failure.
- A timeout: note "&lt;check name> timed out after &lt;TIMEOUT_S> s."
- A non-zero exit: failure "&lt;check name> failed:" then a newline and the last TAIL_LINES lines of the output.

Verdict:
- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.
- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then "Checks still failing (&lt;names joined by ', '>): the verifier will report them."
- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.

Models used:
- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.
- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.
- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.

### <a id="k16"></a>K16: Hook flow: dispatch, settings, fail open and exit codes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K14](#k14), [K15](#k15) | [K17](#k17), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/flow.py`

**Done when:** `uv run pytest tests/module/rule/hook -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.

**Brief:**

Implement `HookFlow`, the module that `hscaffold hook <name>` calls, so that the tests of K06 pass unchanged.

What it does:
- lists the hooks;
- refuses an unknown name with `SEHookUnknownError`, exit 2, listing the known hooks (REQ-T13-01, AC 5);
- reads the event from the standard input, and fails open on an unreadable event (REQ-T13-02, AC 3);
- loads `rules.hooks` from the project's `harness.yaml`. A missing or invalid file gives the defaults with a WARNING, because a hook never fails;
- runs the hook's `decide` with `asyncio.run`;
- writes the decision's messages on stderr, and maps the verdict to the exit code: allow 0, report or refuse 2 (I-T13-01).

It holds no tool knowledge beyond the reader.

Rules (AGENT.md):
- The logger is the last constructor argument.
- Log at ERROR just before the raise, with lazy arguments.
- Never log an event's values.
- Write to the streams it was given, never with `print`.
- Write messages as cause and action sentences.

Specifications:
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md
- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): flow 1a.
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md

Interface (the tests and the code meet on it): hscaffold.module.rule.hook.flow.HookFlow

Attributes:
- CONFIG_FILE: ClassVar[str] = "harness.yaml"
- MODULE: ClassVar[str] = "rules"

Methods:
- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None
  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.
- names(self) -> List[str]. The sorted names of the hooks: ["check-touched", "format-edited"] by default.
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode

Behaviour of answer, in order:
- show_list: writes one line per hook, "&lt;name>  &lt;MODULE>", to out, reads nothing, and returns ExitCode.SUCCESS.
- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.
- Otherwise:
  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).
  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).
  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):
     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;
     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;
     - config.rules is None: RuleHooksConfig();
     - else config.rules.hooks.
  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.
  5. Each message of decision.messages is written to err, followed by "\n".
  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.

Types used:
- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.
- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.
- FormatEditedHook: hscaffold.module.rule.hook.format.edited.
- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.
- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.
- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.
- HookName and HookVerdict: hscaffold.model.rule.hook.enums.
- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.
- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.
- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.

### <a id="k21"></a>K21: READMEs of the Python and TypeScript packs and of pack/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/pack/python/README.md`
- `src/hscaffold/pack/python/.graphify/`
- `src/hscaffold/pack/typescript/README.md`
- `src/hscaffold/pack/typescript/.graphify/`
- `src/hscaffold/pack/README.md`
- `src/hscaffold/pack/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack/python`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack/typescript` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack` print nothing.

**Brief:**

Update the READMEs of `src/hscaffold/pack/python/`, `src/hscaffold/pack/typescript/` and `src/hscaffold/pack/` (which holds the `LanguagePack` interface in `pack.py`, so it is no container) for the hook sets this ticket adds as pack data. Follow the `readme` skill (`.claude/skills/readme/`, TKT-29).

Cover:
- Each pack's `hook/hook-set.yaml`: its formatter (ruff format, or Prettier), the files it needs, and its layer checks with their cost classes. Light checks run in the check-touched hook, and heavy ones are left to the verifier.
- In `pack/README.md`, how a pack declares its hooks: name, a pattern on the path, the command with `{file}` or `{files}`, the files it needs, and the cost class. Say that the rules module reads the file beside the pack's module, with no engine change (REQ-T02-01).

Update the diagrams and the layout trees. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.

Specifications:
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md

Write in plain British English, without em dashes.

### <a id="k17"></a>K17: hscaffold hook command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K16](#k16) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/hook/__init__.py`
- `src/hscaffold/command/hook/hook.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold` pass. `echo '{}' | uv run hscaffold hook format-edited` exits 0.

**Brief:**

Implement `HookCommand`, the command class of `hscaffold hook <name>` (Q10's proposed name), and register it in `HscaffoldCommand.application()`, so that the tests of K07 pass unchanged.

Why `command/hook/hook.py` and not `command/hook.py`: `src/hscaffold/command/` already holds five Python files (`hscaffold.py`, `lifecycle.py`, `uninstall.py`, `upgrade.py`, `doctor.py`). The class goes in a sub-folder, as `command/rule/rule.py` does (AGENT.md, five files a folder).

Rules from the Harness-Scaffold section of AGENT.md:
- Typer is imported only in `command/`.
- The command class holds no branch, loop, `try`, `with` or comprehension: it calls `HookFlow` and leaves with its exit code through `LifecycleCommand._leave`.
- Nothing reads `sys.argv`.
- The command runs through the `hscaffold` binary on every system, with no shell script (NFR-PLAT-01, TICKET AC 7).

Model it on `src/hscaffold/command/rule/rule.py` and `src/hscaffold/command/doctor.py`.

Specifications:
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md
- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): `--tool` and `--mode`.
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md

Interface (the tests and the code meet on it): 1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)
LifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.

Attributes:
- NAME: ClassVar[str] = "hook"
- HELP: ClassVar[str] = "Run a hook of the catalogue, with the AI tool's event on the standard input."
- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]

Methods:
- __init__(self, logger: Optional[Logger] = None) -> None
- callback(self) -> Callable[..., None]. Returns self.hook.
- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option("--list", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option("--tool", help=HookCommand.TOOL_HELP)] = "claude", mode: Annotated[str, typer.Option("--mode", help=HookCommand.MODE_HELP)] = "local") -> None
  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).

2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).

3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow
- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.
- names(self) -> List[str]. Returns ["check-touched", "format-edited"].
- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode
  - show_list: one line per hook, "&lt;name>  rules", on stdout, and SUCCESS.
  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.
  - An unreadable event: SUCCESS.
  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).
  - format-edited always gives ALLOW.
  - check-touched outside a linked Git worktree gives ALLOW.

### <a id="k19"></a>K19: README of module/rule for the hooks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K11](#k11), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/README.md`
- `src/hscaffold/module/rule/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.

**Brief:**

Update `src/hscaffold/module/rule/README.md` for the hooks this ticket adds in `module/rule/hook/`, following the `readme` skill (`.claude/skills/readme/`, TKT-29).

Cover:
- the `Hook` base;
- `HookEventReader`;
- `HookSetFile`, which reads each pack's `hook/hook-set.yaml`;
- `FormatEditedHook`, which formats the edited file only and never fails on a missing tool (BR-F7-03);
- `CheckTouchedHook`, which runs the light checks of the layers touched in the worker's worktree, at most `max-fix-rounds` times, with heavy checks left to the verifier;
- `HookFlow`, with its exit codes;
- the `SEHook*Error` family.

Add:
- a Mermaid flowchart of the two hooks;
- the `harness.yaml` keys `rules.hooks.format`, `rules.hooks.check` and `rules.hooks.max-fix-rounds`;
- how an AI tool runs `hscaffold hook format-edited` and `hscaffold hook check-touched`.

Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`. Do not touch `src/hscaffold/module/README.md`, a container README.

Specifications:
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md

Write in plain British English, without em dashes.

### <a id="k20"></a>K20: README of command for hscaffold hook

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update `src/hscaffold/command/README.md` for the new `hscaffold hook <name>` command (`command/hook/hook.py`, `HookCommand`), following the `readme` skill (`.claude/skills/readme/`, TKT-29).

Cover:
- usage: `hscaffold hook format-edited`, `hscaffold hook check-touched`, `--list`, `--tool` and `--mode`;
- the event on the standard input;
- the exit codes: 0 to allow, 2 to send failures back or for an unknown hook;
- that it holds no logic and calls `HookFlow` of the rules module;
- that it runs the same on Windows, macOS and Linux through the binary, with no shell script (NFR-PLAT-01).

Update the command list, the diagram and the layout tree. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

Specifications:
- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md
- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md
- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md
- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md

Write in plain British English, without em dashes.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the hook models: pack hook data and hook contract",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/language/pack/hook/formatter/test_formatter.py",
      "tests/model/language/pack/hook/check/test_check.py",
      "tests/model/language/pack/hook/set/test_set.py",
      "tests/model/rule/hook/test_enums.py",
      "tests/model/rule/hook/event/test_event.py",
      "tests/model/rule/hook/decision/test_decision.py"
    ],
    "brief": "Write the tests of the new Pydantic models, before they exist.\n\nModels to test:\n- The language packs' hook data: `HookFormatter`, `HookCheck` and `HookSet` in `hscaffold.model.language.pack.hook`.\n- The hook contract of I-T13-01: `HookName`, `HookVerdict`, `HookEvent` and `HookDecision` in `hscaffold.model.rule.hook`.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): the section 'Commands and configuration' describes the pack data as name, a pattern on the path, the command with {file} or {files}, and the files it needs.\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): HookEvent and HookDecision.\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).\n- Repository layout: docs/specs/03-technical/repository-layout.md.\n\nFollow AGENT.md, section Tests:\n- Each model gets one `Test<Model>` class with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.\n- `test_enums.py` holds one `TestEnums` class.\n- Assert the specific `SE` exception, use `pytest.mark.parametrize`, and no mocks.\n- Name tests as sentences, and use no `__init__.py`.\n\nKeys are kebab-case (D38): `cost-class` and `agent-id` round-trip through `model_dump(by_alias=True)` and `model_validate`, and the snake_case names are accepted too. Model the style on `tests/model/language/pack/toolchain/` and on `tests/model/config/rule/test_config.py`.\n\nThe tests fail only because the modules do not exist yet.\n\nInterface (the tests and the code meet on it): Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).\n\nShape of every model:\n- Pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- Every field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception.\n- Exceptions are built as SE*(cause: str, action: str).\n\n1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)\n- name: str. Stripped and not empty, else SEHookFormatterInvalidName.\n- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, at least one item holding \"{file}\", else SEHookFormatterInvalidCommand.\n- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.\n- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.\n\n2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)\n- name: str. Stripped and not empty, else SEHookCheckInvalidName.\n- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly \"{files}\" is later replaced by the matched paths. A command without it runs once as it is.\n- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.\n- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, \"heavy\" or \"light\". None becomes light. Anything else raises SEHookCheckInvalidCostClass.\n- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.\n\n3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)\n- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.\n- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.\n- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.\n- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.\n\nPackage hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.\n\n4) hscaffold.model.rule.hook.enums\n- HookName(StrEnum): CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\".\n- HookVerdict(StrEnum): ALLOW = \"allow\", REFUSE = \"refuse\", REPORT = \"report\".\n- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.\n\n5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)\n- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.\n- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.\n- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.\n- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.\n- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.\n- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.\n\n6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)\n- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.\n- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.\n- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.\n\nSEInvalidModelException is imported from hscaffold.exception.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the six files. `uv run pytest tests/convention -n 2` passes. `uv run pytest <the six files> -n 2` fails only with ImportError or ModuleNotFoundError on the modules of the pinned interface.",
    "interface": "Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).\n\nShape of every model:\n- Pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- Every field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception.\n- Exceptions are built as SE*(cause: str, action: str).\n\n1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)\n- name: str. Stripped and not empty, else SEHookFormatterInvalidName.\n- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, at least one item holding \"{file}\", else SEHookFormatterInvalidCommand.\n- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.\n- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.\n\n2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)\n- name: str. Stripped and not empty, else SEHookCheckInvalidName.\n- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly \"{files}\" is later replaced by the matched paths. A command without it runs once as it is.\n- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.\n- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, \"heavy\" or \"light\". None becomes light. Anything else raises SEHookCheckInvalidCostClass.\n- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.\n\n3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)\n- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.\n- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.\n- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.\n- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.\n\nPackage hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.\n\n4) hscaffold.model.rule.hook.enums\n- HookName(StrEnum): CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\".\n- HookVerdict(StrEnum): ALLOW = \"allow\", REFUSE = \"refuse\", REPORT = \"report\".\n- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.\n\n5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)\n- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.\n- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.\n- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.\n- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.\n- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.\n- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.\n\n6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)\n- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.\n- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.\n- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.\n\nSEInvalidModelException is imported from hscaffold.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the rules.hooks configuration section",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/config/rule/hook/test_config.py",
      "tests/model/config/rule/test_config.py"
    ],
    "brief": "Write the tests of the new `rules.hooks` section of `harness.yaml`, before it exists:\n- `RuleHooksConfig`, with the keys `format`, `check` and `max-fix-rounds`.\n- The new `hooks` field of `RulesConfig`.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): the keys `rules.hooks.format` and `rules.hooks.check` default to true, and `rules.hooks.max-fix-rounds` defaults to 2.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md): the hooks are switched on and off by these keys.\n\nWhat to write:\n- In `tests/model/config/rule/hook/test_config.py`, a `TestRuleHooksConfig` class with the six model tests of AGENT.md (Tests). Cover a bool refused for `max-fix-rounds`, the bounds 0 and 10 accepted, -1 and 11 refused, and a string refused for `format` and `check`.\n- In the existing `tests/model/config/rule/test_config.py`, extend `TestRulesConfig`:\n  - the default `hooks` is `RuleHooksConfig()`;\n  - a mapping under `hooks` is read;\n  - None becomes the default;\n  - a value that is not a mapping raises `SERulesConfigInvalidHooks`;\n  - the round trip keeps `hooks` and its kebab-case keys.\n- Keep every existing test passing as written, adapting only the assertions on the full set of defaults or keys that the new field changes.\n\nAssert the specific exceptions. Use no mocks and no `__init__.py`.\n\nInterface (the tests and the code meet on it): 1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)\nHarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.\n- SECTION: ClassVar[str] = \"rules.hooks\"\n- FIX_ROUNDS_MIN: ClassVar[int] = 0\n- FIX_ROUNDS_MAX: ClassVar[int] = 10\n- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.\n- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.\n- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.\n- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode=\"before\".\n- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.\n\n2) hscaffold.model.config.rule.config.RulesConfig gains one field:\n- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.\n- Its validator validate_hooks (mode=\"before\"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.\n- The other fields of RulesConfig are unchanged.\n\n3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.\n\nThe field is `fix_rounds` in Python and `max-fix-rounds` in harness.yaml; its bounds are `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` and its exception `SERuleHooksConfigInvalidFixRounds`.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/model/config/rule -n 2` fails only on the imports, or on the missing `hooks` field of the pinned interface.",
    "interface": "1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)\nHarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.\n- SECTION: ClassVar[str] = \"rules.hooks\"\n- FIX_ROUNDS_MIN: ClassVar[int] = 0\n- FIX_ROUNDS_MAX: ClassVar[int] = 10\n- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.\n- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.\n- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.\n- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode=\"before\".\n- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.\n\n2) hscaffold.model.config.rule.config.RulesConfig gains one field:\n- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.\n- Its validator validate_hooks (mode=\"before\"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.\n- The other fields of RulesConfig are unchanged.\n\n3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the hook errors, the event reader and the hook-set file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/event/test_reader.py",
      "tests/module/rule/hook/set/test_file.py",
      "tests/module/rule/exception/test_hook_errors.py"
    ],
    "brief": "Write the tests of the base of the rules module's hooks, before it exists.\n\nWhat to cover:\n- `HookEventReader` turns the JSON an AI tool sends on stdin into a `HookEvent`:\n  - Claude Code's PostToolUse shape `{\"cwd\": ..., \"hook_event_name\": \"PostToolUse\", \"tool_name\": \"Edit\", \"tool_input\": {\"file_path\": ...}}`;\n  - the SubagentStop shape with `agent_id`;\n  - an absolute file path inside cwd made relative and POSIX, including a Windows-style path built with `Path` on the current system;\n  - a path outside cwd giving no path;\n  - broken JSON, a JSON list and a missing cwd raising `SEHookEventUnreadableError`.\n- `HookSetFile` loads a `hook-set.yaml`:\n  - a valid file written in `tmp_path`;\n  - a missing file, bad YAML, a list at the top and an invalid formatter each raising `SEHookSetUnreadableError`, with a cause that names the file.\n- `of_pack` returns None for a stand-in pack class whose module folder has no `hook/hook-set.yaml`. Define that class in the test file and write it to `tmp_path`, or use a class of an existing module with no hook folder, such as `hscaffold.pack.pack.LanguagePack` itself.\n- `installed()` with a stand-in `Registry` built on a real `EntryPointScanner` substitute: skip that case if it needs mocks. At least check that `installed()` on the real registry returns a list of `HookSet`.\n- The four error classes carry their exit codes: `SEHookUnknownError.EXIT_CODE == ExitCode.USAGE`, and the others carry `ExitCode.FAILURE`.\n\nSpecifications:\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): `read_event`, `SEHookUnknown`, `SEHookEventUnreadable`.\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): error flow 1a.\n- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): paths behave the same on Windows, macOS and Linux.\n\nFollow AGENT.md, section Tests: one `Test<Subject>` class per file, sentence names, no mocks, no `__init__.py`.\n\nInterface (the tests and the code meet on it): 1) hscaffold.module.rule.exception, file hook_errors.py\nOne family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).\n- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.\n- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.\n- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.\n- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.\nSEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.\n\n2) hscaffold.module.rule.hook.hook.Hook(ABC)\nThe base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).\n- NAME: ClassVar[HookName]\n- __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\nImports:\n- HookName: hscaffold.model.rule.hook.enums\n- HookEvent: hscaffold.model.rule.hook.event.event\n- HookDecision: hscaffold.model.rule.hook.decision.decision\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config\n\n3) hscaffold.module.rule.hook.event.reader.HookEventReader\n- __init__(self, logger: Optional[Logger] = None) -> None\n- read(self, name: HookName, raw: str, tool: str) -> HookEvent\n  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.\n  - cwd must be a non-empty string.\n  - paths: the edited file, made relative to cwd and written in POSIX form (\"src/app.py\"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].\n  - agent_id is kept when it is a non-empty string, else None.\n  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).\n  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.\n\n4) hscaffold.module.rule.hook.set.file.HookSetFile\n- FOLDER: ClassVar[str] = \"hook\"\n- FILE_NAME: ClassVar[str] = \"hook-set.yaml\"\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().\n- load(self, path: Path) -> HookSet\n  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.\n  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.\n- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]\n  - Reads <folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.\n  - Returns None when there is no such file.\n  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.\n- installed(self) -> List[HookSet]\n  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.\n  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the three files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/event tests/module/rule/hook/set tests/module/rule/exception -n 2` fails only with ImportError on the modules of the pinned interface.",
    "interface": "1) hscaffold.module.rule.exception, file hook_errors.py\nOne family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).\n- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.\n- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.\n- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.\n- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.\nSEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.\n\n2) hscaffold.module.rule.hook.hook.Hook(ABC)\nThe base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).\n- NAME: ClassVar[HookName]\n- __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\nImports:\n- HookName: hscaffold.model.rule.hook.enums\n- HookEvent: hscaffold.model.rule.hook.event.event\n- HookDecision: hscaffold.model.rule.hook.decision.decision\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config\n\n3) hscaffold.module.rule.hook.event.reader.HookEventReader\n- __init__(self, logger: Optional[Logger] = None) -> None\n- read(self, name: HookName, raw: str, tool: str) -> HookEvent\n  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.\n  - cwd must be a non-empty string.\n  - paths: the edited file, made relative to cwd and written in POSIX form (\"src/app.py\"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].\n  - agent_id is kept when it is a non-empty string, else None.\n  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).\n  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.\n\n4) hscaffold.module.rule.hook.set.file.HookSetFile\n- FOLDER: ClassVar[str] = \"hook\"\n- FILE_NAME: ClassVar[str] = \"hook-set.yaml\"\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().\n- load(self, path: Path) -> HookSet\n  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.\n  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.\n- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]\n  - Reads <folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.\n  - Returns None when there is no such file.\n  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.\n- installed(self) -> List[HookSet]\n  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.\n  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the format-edited hook",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/format/test_edited.py",
      "tests/module/rule/hook/format/helpers.py"
    ],
    "brief": "Write the tests of `FormatEditedHook`, the format step of UC-F7-04, before it exists. Use the ticket's test folder `tests/module/rule/hook/format/`.\n\nWorking material:\n- Use real processes, never mocks. In `helpers.py`, write small fake formatter scripts into `tmp_path` and run them with `sys.executable`, so the tests run the same on Windows, macOS and Linux (NFR-PLAT-01, AC 7):\n  - one that rewrites the file it is given;\n  - one that fails with a message and exit 1;\n  - one that sleeps.\n- Build the `HookSet` and `HookFormatter` models directly and pass them as `sets=[...]`.\n- Build the `HookEvent` directly, with `cwd=str(tmp_path)` and relative `paths`.\n\nCases, each an acceptance criterion of TICKET.md:\n1. The matching formatter formats only the edited file. A second file it would also change stays as it was.\n2. A second set's formatter is used for a path only it matches, such as a `.ts` file next to a Python set.\n3. A formatter whose executable does not exist, for example `[\"hscaffold-no-such-tool\", \"{file}\"]`, gives verdict ALLOW and a message that holds the tool's name.\n4. A path no formatter matches, such as `README.md`, gives ALLOW, no message, and the file unchanged.\n5. A formatter that fails gives ALLOW and a message holding its output, and the file's bytes are exactly as before, even when the failing script wrote to it first.\n\nAlso cover:\n- A missing `needs` file gives ALLOW and a message naming the file (BR-F7-03).\n- `settings=RuleHooksConfig(format=False)` runs nothing.\n- An empty `paths` gives ALLOW with no message.\n- A path to a file that does not exist gives ALLOW with no message.\n- Timeout: optional. If you test it, lower `TIMEOUT_S` with a subclass defined in `helpers.py`. Assert ALLOW and the file unchanged.\n\nAssert substrings of the messages, never their full text.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 1 to 3, flows 2a, 3a and 3b.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md), AC 2.\n\nUse one `TestFormatEditedHook` class.\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED\n- TIMEOUT_S: ClassVar[int] = 120\n- TAIL_LINES: ClassVar[int] = 20\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nThe verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:\n- settings.format is False, or event.paths is empty: no message, nothing run.\n- Each path of event.paths is relative to root = Path(event.cwd).\n- A file that does not exist is skipped with no message.\n- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).\n- A needs path missing under root gives the message \"<formatter name> skipped: <need> is missing, <path> was not formatted.\" and nothing runs.\n- Otherwise the formatter's command runs, with each \"{file}\" in an item replaced by the path, in root:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();\n  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);\n  - the result is read from command.result (FixedCommandResult with exit_code and output).\n- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives \"<argv[0]> is not installed, <path> was not formatted.\"\n- A timeout gives \"<formatter name> timed out after <TIMEOUT_S> s on <path>.\" and the file's bytes are restored.\n- A non-zero exit gives one message, \"<formatter name> failed on <path>:\" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.\n- Exit 0 gives no message (logged at INFO).\n\nModels used:\n- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/format -n 2` fails only with ImportError on the modules of the pinned interface.",
    "interface": "hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED\n- TIMEOUT_S: ClassVar[int] = 120\n- TAIL_LINES: ClassVar[int] = 20\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nThe verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:\n- settings.format is False, or event.paths is empty: no message, nothing run.\n- Each path of event.paths is relative to root = Path(event.cwd).\n- A file that does not exist is skipped with no message.\n- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).\n- A needs path missing under root gives the message \"<formatter name> skipped: <need> is missing, <path> was not formatted.\" and nothing runs.\n- Otherwise the formatter's command runs, with each \"{file}\" in an item replaced by the path, in root:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();\n  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);\n  - the result is read from command.result (FixedCommandResult with exit_code and output).\n- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives \"<argv[0]> is not installed, <path> was not formatted.\"\n- A timeout gives \"<formatter name> timed out after <TIMEOUT_S> s on <path>.\" and the file's bytes are restored.\n- A non-zero exit gives one message, \"<formatter name> failed on <path>:\" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.\n- Exit 0 gives no message (logged at INFO).\n\nModels used:\n- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the check-touched hook, its worktree reader and its fix rounds",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/check/test_change.py",
      "tests/module/rule/hook/check/test_round.py",
      "tests/module/rule/hook/check/test_touched.py",
      "tests/module/rule/hook/check/helpers.py"
    ],
    "brief": "Write the tests of the check step of UC-F7-04, before it exists:\n- `WorkerChange` reads a worker's linked worktree and the files it changed.\n- `FixRound` counts how often a worker was sent back.\n- `CheckTouchedHook` runs the checks of the layers the change touched, and sends the failures back at most `max-fix-rounds` times.\n\nWorking material:\n- Use real Git, never mocks. In `helpers.py`, build a repository in `tmp_path`:\n  - `git init`, a commit with a local `user.name` and `user.email` set through `-c`, so no global configuration is needed;\n  - a linked worktree made with `git worktree add --detach`;\n  - fake check scripts run with `sys.executable`: one that passes, and one that prints a failure and exits 1.\n- Skip the tests when `shutil.which(\"git\")` is None.\n\nCases:\n- `WorkerChange.worktree`:\n  - gives `(top, git_dir)` inside a linked worktree;\n  - gives None in the main checkout and in a folder outside Git.\n- `changed_paths`:\n  - lists a modified file and an untracked file, in sorted POSIX form;\n  - leaves out a deleted file.\n- `FixRound`:\n  - `count` is 0 at first, and stays 0 for an unreadable file;\n  - `advance` returns 1, then 2;\n  - `reset` brings it back to 0.\n- `CheckTouchedHook`:\n  - A change made only of Markdown runs no command and gives ALLOW. Use a check whose script would fail if run (UC AC 4).\n  - A failing check gives REPORT, with its message and `FIX_MESSAGE`, the first two times. The third time it gives ALLOW with the 'still failing' message: after two rounds the worker is let go (TICKET AC 6).\n  - `fix_rounds=0` lets the worker go at once.\n  - A passing run resets the counter.\n  - A check with a missing executable is a note, never a failure, so the verdict is ALLOW (BR-F7-03).\n  - A HEAVY check is not run, and is noted as left to the verifier.\n  - A missing `needs` file is noted.\n  - `settings.check=False` runs nothing.\n  - An event whose cwd is the main checkout gives ALLOW with no message.\n  - An item `{files}` is replaced by the matched paths only. Have the passing script write its arguments to a file, and assert on them.\n\nAssert substrings of the messages.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 4 to 8, flows 5a, 6a, 6b and 6c.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): check-touched.\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): the REPORT decision.\n\nUse one `Test<Subject>` class per file.\n\nInterface (the tests and the code meet on it): 1) hscaffold.module.rule.hook.check.change.WorkerChange\n- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().\n- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]\n  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.\n  - Returns None in a main checkout and outside Git.\n  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.\n- async changed_paths(self, top: Path) -> List[str]\n  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).\n\n2) hscaffold.module.rule.hook.check.round.FixRound\n- FILE_NAME: ClassVar[str] = \"hscaffold-check-touched-rounds\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- count(self) -> int. Returns 0 when the file is missing or unreadable.\n- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.\n- reset(self) -> None. Removes the file, missing_ok.\n\n3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME = HookName.CHECK_TOUCHED\n- TIMEOUT_S: ClassVar[int] = 300\n- TAIL_LINES: ClassVar[int] = 20\n- FIX_MESSAGE: ClassVar[str] = \"Fix these failures within the files of your task, or report the task as blocked.\"\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nBehaviour:\n- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.\n- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.\n- A needs path missing under top: note \"<check name> skipped: <need> is missing.\", not run.\n- cost_class == CostClass.HEAVY: note \"<check name> left to the verifier: no heavy-work slot for hooks.\", not run.\n- Otherwise the command runs, with an item exactly \"{files}\" replaced by the matched paths, in top:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();\n  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);\n  - the result is read from command.result.\n- SEFixedCommandUnstartable: note \"<argv[0]> is not installed, <check name> was not run.\" This is never a failure.\n- A timeout: note \"<check name> timed out after <TIMEOUT_S> s.\"\n- A non-zero exit: failure \"<check name> failed:\" then a newline and the last TAIL_LINES lines of the output.\n\nVerdict:\n- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.\n- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then \"Checks still failing (<names joined by ', '>): the verifier will report them.\"\n- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.\n\nModels used:\n- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.\n- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.\n- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on the four files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/check -n 2` fails only with ImportError on the modules of the pinned interface.",
    "interface": "1) hscaffold.module.rule.hook.check.change.WorkerChange\n- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().\n- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]\n  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.\n  - Returns None in a main checkout and outside Git.\n  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.\n- async changed_paths(self, top: Path) -> List[str]\n  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).\n\n2) hscaffold.module.rule.hook.check.round.FixRound\n- FILE_NAME: ClassVar[str] = \"hscaffold-check-touched-rounds\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- count(self) -> int. Returns 0 when the file is missing or unreadable.\n- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.\n- reset(self) -> None. Removes the file, missing_ok.\n\n3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME = HookName.CHECK_TOUCHED\n- TIMEOUT_S: ClassVar[int] = 300\n- TAIL_LINES: ClassVar[int] = 20\n- FIX_MESSAGE: ClassVar[str] = \"Fix these failures within the files of your task, or report the task as blocked.\"\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nBehaviour:\n- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.\n- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.\n- A needs path missing under top: note \"<check name> skipped: <need> is missing.\", not run.\n- cost_class == CostClass.HEAVY: note \"<check name> left to the verifier: no heavy-work slot for hooks.\", not run.\n- Otherwise the command runs, with an item exactly \"{files}\" replaced by the matched paths, in top:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();\n  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);\n  - the result is read from command.result.\n- SEFixedCommandUnstartable: note \"<argv[0]> is not installed, <check name> was not run.\" This is never a failure.\n- A timeout: note \"<check name> timed out after <TIMEOUT_S> s.\"\n- A non-zero exit: failure \"<check name> failed:\" then a newline and the last TAIL_LINES lines of the output.\n\nVerdict:\n- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.\n- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then \"Checks still failing (<names joined by ', '>): the verifier will report them.\"\n- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.\n\nModels used:\n- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.\n- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.\n- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the hook flow: dispatch, list, unknown hook, fail open, exit codes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/test_flow.py",
      "tests/module/rule/hook/stand_in_hook.py"
    ],
    "brief": "Write the tests of `HookFlow`, before it exists. `HookFlow` is the module `hscaffold hook <name>` calls.\n\nIn `stand_in_hook.py`, write a `StandInHook(Hook)` whose NAME and returned `HookDecision` are given to its constructor, and which records the event and settings it received.\n\nUse `io.StringIO` for `source`, `out` and `err`, and a `tmp_path` cwd in the JSON event. Use no mocks.\n\nCases:\n- `names()` is `[\"check-touched\", \"format-edited\"]` with the default hooks.\n- `--list`: `answer(None, True, \"claude\", \"local\")` writes one line per hook, with the name and `rules`, and returns `ExitCode.SUCCESS`.\n- An unknown name, and a None name without `--list`, raise `SEHookUnknownError`. Its cause lists both known hooks, and its exit code is 2 (REQ-T13-01, AC 5).\n- An unreadable event (broken JSON) returns SUCCESS and runs no hook, so the hooks fail open (REQ-T13-02, AC 3).\n- An ALLOW decision returns SUCCESS and writes each message to `err`.\n- A REPORT decision returns `ExitCode.USAGE` (2) and writes its messages to `err`.\n- A REFUSE decision returns 2.\n- With no `harness.yaml` in cwd, the hook gets the default `RuleHooksConfig()`.\n- With a `harness.yaml` that sets `rules.hooks.max-fix-rounds: 1`, the hook gets 1. Write a minimal valid `harness.yaml`, as in the existing rules tests under `tests/module/rule/`.\n- With an invalid `harness.yaml`, the hook gets the defaults and the flow returns SUCCESS.\n- With `modules.rules: false`, no hook runs and the flow returns SUCCESS.\n\nSpecifications:\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): AC 4 and 5.\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 2 and 3.\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): flow 1a.\n\nUse one `TestHookFlow` class.\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.hook.flow.HookFlow\n\nAttributes:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- MODULE: ClassVar[str] = \"rules\"\n\nMethods:\n- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None\n  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.\n- names(self) -> List[str]. The sorted names of the hooks: [\"check-touched\", \"format-edited\"] by default.\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n\nBehaviour of answer, in order:\n- show_list: writes one line per hook, \"<name>  <MODULE>\", to out, reads nothing, and returns ExitCode.SUCCESS.\n- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.\n- Otherwise:\n  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).\n  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).\n  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):\n     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;\n     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;\n     - config.rules is None: RuleHooksConfig();\n     - else config.rules.hooks.\n  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.\n  5. Each message of decision.messages is written to err, followed by \"\\n\".\n  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.\n\nTypes used:\n- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.\n- FormatEditedHook: hscaffold.module.rule.hook.format.edited.\n- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.\n- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.\n- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/module/rule/hook/test_flow.py -n 2` fails only with ImportError on the modules of the pinned interface.",
    "interface": "hscaffold.module.rule.hook.flow.HookFlow\n\nAttributes:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- MODULE: ClassVar[str] = \"rules\"\n\nMethods:\n- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None\n  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.\n- names(self) -> List[str]. The sorted names of the hooks: [\"check-touched\", \"format-edited\"] by default.\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n\nBehaviour of answer, in order:\n- show_list: writes one line per hook, \"<name>  <MODULE>\", to out, reads nothing, and returns ExitCode.SUCCESS.\n- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.\n- Otherwise:\n  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).\n  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).\n  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):\n     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;\n     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;\n     - config.rules is None: RuleHooksConfig();\n     - else config.rules.hooks.\n  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.\n  5. Each message of decision.messages is written to err, followed by \"\\n\".\n  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.\n\nTypes used:\n- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.\n- FormatEditedHook: hscaffold.module.rule.hook.format.edited.\n- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.\n- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.\n- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the hscaffold hook command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/hook/test_hook.py",
      "tests/command/test_hscaffold.py"
    ],
    "brief": "Write the tests of `HookCommand`, before it exists. `HookCommand` is the command class of `hscaffold hook <name>` (Q10's proposed name). Typer is only in `command/`, and the command holds no logic.\n\nWhat to write:\n- In `tests/command/hook/test_hook.py`, invoke the application of `HscaffoldCommand().application()` with Typer's `CliRunner`, as `tests/command/rule/test_rule.py` does, with the same plain-text environment.\n- In `tests/command/test_hscaffold.py`, add an assertion that `hook` is a registered command. Keep every existing test.\n\nCases:\n- `HookCommand.NAME == \"hook\"`, and the command appears in the help of `hscaffold --help`.\n- `hscaffold hook --list` exits 0 and prints `format-edited` and `check-touched`.\n- `hscaffold hook no-such-hook` exits 2 and names the known hooks (REQ-T13-01, AC 5).\n- `hscaffold hook format-edited` exits 0:\n  - when given broken JSON on stdin (fail open, REQ-T13-02, AC 3);\n  - when given a PostToolUse event for a Markdown file in a `tmp_path` cwd, which no formatter matches (UC-F7-04, flow 2a).\n- `hscaffold hook check-touched` exits 0 with an event whose cwd is a folder outside Git.\n- `--tool` and `--mode` are accepted.\n\nDo not depend on uv, ruff or pnpm being installed. Use no mocks.\n\nSpecifications:\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md).\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md).\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md).\n- NFR-PLAT-01 (docs/specs/05-non-functional/platforms.md): no shell script.\n\nInterface (the tests and the code meet on it): 1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)\nLifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.\n\nAttributes:\n- NAME: ClassVar[str] = \"hook\"\n- HELP: ClassVar[str] = \"Run a hook of the catalogue, with the AI tool's event on the standard input.\"\n- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]\n\nMethods:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- callback(self) -> Callable[..., None]. Returns self.hook.\n- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option(\"--list\", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option(\"--tool\", help=HookCommand.TOOL_HELP)] = \"claude\", mode: Annotated[str, typer.Option(\"--mode\", help=HookCommand.MODE_HELP)] = \"local\") -> None\n  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).\n\n2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).\n\n3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow\n- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.\n- names(self) -> List[str]. Returns [\"check-touched\", \"format-edited\"].\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n  - show_list: one line per hook, \"<name>  rules\", on stdout, and SUCCESS.\n  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.\n  - An unreadable event: SUCCESS.\n  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).\n  - format-edited always gives ALLOW.\n  - check-touched outside a linked Git worktree gives ALLOW.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/command/hook -n 2` fails only with ImportError on hscaffold.command.hook.hook. The tests of `tests/command/test_hscaffold.py` that existed before still pass.",
    "interface": "1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)\nLifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.\n\nAttributes:\n- NAME: ClassVar[str] = \"hook\"\n- HELP: ClassVar[str] = \"Run a hook of the catalogue, with the AI tool's event on the standard input.\"\n- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]\n\nMethods:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- callback(self) -> Callable[..., None]. Returns self.hook.\n- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option(\"--list\", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option(\"--tool\", help=HookCommand.TOOL_HELP)] = \"claude\", mode: Annotated[str, typer.Option(\"--mode\", help=HookCommand.MODE_HELP)] = \"local\") -> None\n  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).\n\n2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).\n\n3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow\n- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.\n- names(self) -> List[str]. Returns [\"check-touched\", \"format-edited\"].\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n  - show_list: one line per hook, \"<name>  rules\", on stdout, and SUCCESS.\n  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.\n  - An unreadable event: SUCCESS.\n  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).\n  - format-edited always gives ALLOW.\n  - check-touched outside a linked Git worktree gives ALLOW.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the Python and TypeScript packs' hook sets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/pack/python/hook/test_set.py",
      "tests/pack/typescript/hook/test_set.py"
    ],
    "brief": "Write the tests of the hook set each language pack declares as pack data, before the YAML files exist. The ticket's test folders are `tests/pack/python/hook/` and `tests/pack/typescript/hook/`.\n\nEach file loads its pack's set with `HookSetFile().of_pack(PythonPack)` or `HookSetFile().of_pack(TypeScriptPack)`, and checks:\n- the pack id;\n- the formatter: its name, its pattern matching the pack's files and not the others, and its command, which holds `{file}` once, so that only the edited file is formatted (TICKET AC 1 and 2);\n- the formatter's `needs`;\n- the checks: their names, commands and cost classes exactly as in the pinned interface.\n\nPattern cases:\n- Python: `src/app.py` and `tests/test_app.py` match, and `README.md` and `src/app.ts` do not.\n- TypeScript: `src/app.ts`, `src/App.vue` and `src/a.tsx` match, and `main.py` and `notes.md` do not.\n- The `pytest collect` pattern matches only paths under a `tests/` folder.\n\nEnd to end: add one test per pack that runs `FormatEditedHook(sets=[the set])` on a `tmp_path` project and asserts that only the edited file changed.\n- Python: a `pyproject.toml`, a badly formatted `a.py` and `b.py`. Guard the test with `pytest.mark.skipif` when `shutil.which(\"uv\")` or `shutil.which(\"ruff\")` is None.\n- TypeScript: mark it skipped unless `pnpm` is on the PATH and `node_modules/.bin/prettier` can be prepared. Keeping it as a skip is acceptable.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data, main flow 2 and 3.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n\nUse one `Test<Subject>` class per file, no mocks, no `__init__.py`.\n\nInterface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.",
    "done_when": "`uv run ruff check` and `uv run ruff format --check` pass on both files. `uv run pytest tests/convention -n 2` passes. `uv run pytest tests/pack/python/hook tests/pack/typescript/hook -n 2` fails only with ImportError on the modules of the pinned interface, or because the YAML files are missing.",
    "interface": "Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Hook models: pack hook data and hook contract",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/language/pack/hook/__init__.py",
      "src/hscaffold/model/language/pack/hook/formatter/__init__.py",
      "src/hscaffold/model/language/pack/hook/formatter/formatter.py",
      "src/hscaffold/model/language/pack/hook/formatter/exception/__init__.py",
      "src/hscaffold/model/language/pack/hook/formatter/exception/hook_formatter_exceptions.py",
      "src/hscaffold/model/language/pack/hook/check/__init__.py",
      "src/hscaffold/model/language/pack/hook/check/check.py",
      "src/hscaffold/model/language/pack/hook/check/exception/__init__.py",
      "src/hscaffold/model/language/pack/hook/check/exception/hook_check_exceptions.py",
      "src/hscaffold/model/language/pack/hook/set/__init__.py",
      "src/hscaffold/model/language/pack/hook/set/set.py",
      "src/hscaffold/model/language/pack/hook/set/exception/__init__.py",
      "src/hscaffold/model/language/pack/hook/set/exception/hook_set_exceptions.py",
      "src/hscaffold/model/rule/hook/__init__.py",
      "src/hscaffold/model/rule/hook/enums.py",
      "src/hscaffold/model/rule/hook/event/__init__.py",
      "src/hscaffold/model/rule/hook/event/event.py",
      "src/hscaffold/model/rule/hook/event/exception/__init__.py",
      "src/hscaffold/model/rule/hook/event/exception/hook_event_exceptions.py",
      "src/hscaffold/model/rule/hook/decision/__init__.py",
      "src/hscaffold/model/rule/hook/decision/decision.py",
      "src/hscaffold/model/rule/hook/decision/exception/__init__.py",
      "src/hscaffold/model/rule/hook/decision/exception/hook_decision_exceptions.py"
    ],
    "brief": "Implement the Pydantic models of the pinned interface, so that the tests of K01 pass unchanged:\n- the pack hook data (UC-F7-04, 'Commands and configuration': name, a pattern on the path, the command with {file} or {files}, the files it needs);\n- the hook contract of I-T13-01: `HookEvent`, `HookDecision` and the enums.\n\nModel them on `src/hscaffold/model/language/pack/toolchain/command/command.py`, for the validators and messages, and on `src/hscaffold/model/fixed/command/result/result.py`, for the kebab-case alias config (D38).\n\nRules (AGENT.md: Pydantic models, Exceptions, Docstrings, File shape):\n- Every field has `Field(description=...)` and a `validate_<field>` with mode=\"before\", without `@classmethod`.\n- Messages read `Invalid <field>: {value!r}.` then `Must be ...`, one sentence per line, the first line ending with `# noqa: E501`.\n- Models never log, and import only `hscaffold.model` and `hscaffold.exception` (D37).\n- One class per file. Exceptions are grouped in `<model>_exceptions.py`, the base first, and re-exported in a sorted `__all__`.\n- Google docstrings, with every field under `Attributes:`. Use `List` and `Optional` from `typing`.\n\nSpecifications:\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\nInterface (the tests and the code meet on it): Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).\n\nShape of every model:\n- Pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- Every field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception.\n- Exceptions are built as SE*(cause: str, action: str).\n\n1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)\n- name: str. Stripped and not empty, else SEHookFormatterInvalidName.\n- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, at least one item holding \"{file}\", else SEHookFormatterInvalidCommand.\n- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.\n- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.\n\n2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)\n- name: str. Stripped and not empty, else SEHookCheckInvalidName.\n- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly \"{files}\" is later replaced by the matched paths. A command without it runs once as it is.\n- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.\n- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, \"heavy\" or \"light\". None becomes light. Anything else raises SEHookCheckInvalidCostClass.\n- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.\n\n3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)\n- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.\n- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.\n- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.\n- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.\n\nPackage hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.\n\n4) hscaffold.model.rule.hook.enums\n- HookName(StrEnum): CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\".\n- HookVerdict(StrEnum): ALLOW = \"allow\", REFUSE = \"refuse\", REPORT = \"report\".\n- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.\n\n5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)\n- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.\n- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.\n- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.\n- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.\n- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.\n- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.\n\n6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)\n- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.\n- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.\n- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.\n\nSEInvalidModelException is imported from hscaffold.exception.",
    "done_when": "`uv run pytest tests/model/language/pack/hook tests/model/rule/hook -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model` and `uv run mypy src/hscaffold` pass.",
    "interface": "Package hscaffold.model.language.pack.hook holds the language packs' hook data (D37).\n\nShape of every model:\n- Pydantic BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True).\n- Every field has a Field(description=...) and a @field_validator(mode=\"before\") named validate_<field> that raises its own exception.\n- Exceptions are built as SE*(cause: str, action: str).\n\n1) hscaffold.model.language.pack.hook.formatter.formatter.HookFormatter(BaseModel)\n- name: str. Stripped and not empty, else SEHookFormatterInvalidName.\n- pattern: str. A Python regular expression, searched with re.search in the POSIX path of the edited file relative to the project root. Stripped and not empty, and it must compile, else SEHookFormatterInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, at least one item holding \"{file}\", else SEHookFormatterInvalidCommand.\n- needs: List[str] = []. Relative POSIX paths inside the project, which must exist before the formatter runs. None becomes []. An absolute path, a '..' segment, a backslash or a non-string raises SEHookFormatterInvalidNeeds.\n- Exceptions, in hscaffold.model.language.pack.hook.formatter.exception (file hook_formatter_exceptions.py, re-exported by the package __init__ in a sorted __all__): SEInvalidHookFormatterException(SEInvalidModelException) first, then SEHookFormatterInvalidCommand, SEHookFormatterInvalidName, SEHookFormatterInvalidNeeds and SEHookFormatterInvalidPattern, each a subclass of SEInvalidHookFormatterException.\n\n2) hscaffold.model.language.pack.hook.check.check.HookCheck(BaseModel)\n- name: str. Stripped and not empty, else SEHookCheckInvalidName.\n- pattern: str. A regular expression searched in each changed POSIX path. It must compile, else SEHookCheckInvalidPattern.\n- command: List[str]. A non-empty list of non-empty strings, else SEHookCheckInvalidCommand. An item exactly \"{files}\" is later replaced by the matched paths. A command without it runs once as it is.\n- needs: List[str] = []. Same rule as in HookFormatter, else SEHookCheckInvalidNeeds.\n- cost_class: CostClass = CostClass.LIGHT, from hscaffold.model.language.pack.enums. Key cost-class. Accepts a CostClass, \"heavy\" or \"light\". None becomes light. Anything else raises SEHookCheckInvalidCostClass.\n- Exceptions, in hscaffold.model.language.pack.hook.check.exception (file hook_check_exceptions.py): SEInvalidHookCheckException(SEInvalidModelException), then SEHookCheckInvalidCommand, SEHookCheckInvalidCostClass, SEHookCheckInvalidName, SEHookCheckInvalidNeeds and SEHookCheckInvalidPattern.\n\n3) hscaffold.model.language.pack.hook.set.set.HookSet(BaseModel)\n- pack: str. The pack id, stripped and not empty, else SEHookSetInvalidPack.\n- formatters: List[HookFormatter] = []. None becomes []. A value that is not a list raises SEHookSetInvalidFormatters.\n- checks: List[HookCheck] = []. None becomes []. A value that is not a list raises SEHookSetInvalidChecks.\n- Exceptions, in hscaffold.model.language.pack.hook.set.exception (file hook_set_exceptions.py): SEInvalidHookSetException(SEInvalidModelException), then SEHookSetInvalidChecks, SEHookSetInvalidFormatters and SEHookSetInvalidPack.\n\nPackage hscaffold.model.rule.hook holds the hook contract of I-T13-01, with the same model shape.\n\n4) hscaffold.model.rule.hook.enums\n- HookName(StrEnum): CHECK_TOUCHED = \"check-touched\", FORMAT_EDITED = \"format-edited\".\n- HookVerdict(StrEnum): ALLOW = \"allow\", REFUSE = \"refuse\", REPORT = \"report\".\n- Both enums carry @unique, list their members under Attributes:, and are sorted by name in the file.\n\n5) hscaffold.model.rule.hook.event.event.HookEvent(BaseModel)\n- name: HookName. Accepts a HookName or its value, else SEHookEventInvalidName.\n- tool: str. The AI coding tool's id, stripped and not empty, else SEHookEventInvalidTool.\n- cwd: str. The working folder the tool sent, stripped and not empty, else SEHookEventInvalidCwd.\n- paths: List[str] = []. POSIX paths relative to cwd. None becomes []. Each must be a non-empty string, else SEHookEventInvalidPaths.\n- agent_id: Optional[str] = None. Key agent-id. A non-empty string or None, else SEHookEventInvalidAgentId.\n- Exceptions, in hscaffold.model.rule.hook.event.exception (file hook_event_exceptions.py): SEInvalidHookEventException(SEInvalidModelException), then SEHookEventInvalidAgentId, SEHookEventInvalidCwd, SEHookEventInvalidName, SEHookEventInvalidPaths and SEHookEventInvalidTool.\n\n6) hscaffold.model.rule.hook.decision.decision.HookDecision(BaseModel)\n- verdict: HookVerdict = HookVerdict.ALLOW. None becomes ALLOW. An unknown value raises SEHookDecisionInvalidVerdict.\n- messages: List[str] = []. Each is one line or block printed to the tool. None becomes []. A value that is not a list of strings raises SEHookDecisionInvalidMessages.\n- Exceptions, in hscaffold.model.rule.hook.decision.exception (file hook_decision_exceptions.py): SEInvalidHookDecisionException(SEInvalidModelException), then SEHookDecisionInvalidMessages and SEHookDecisionInvalidVerdict.\n\nSEInvalidModelException is imported from hscaffold.exception.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "rules.hooks configuration section",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/config/rule/hook/__init__.py",
      "src/hscaffold/model/config/rule/hook/config.py",
      "src/hscaffold/model/config/rule/hook/exception/__init__.py",
      "src/hscaffold/model/config/rule/hook/exception/rule_hooks_config_exceptions.py",
      "src/hscaffold/model/config/rule/config.py",
      "src/hscaffold/model/config/rule/exception/__init__.py",
      "src/hscaffold/model/config/rule/exception/rules_config_exceptions.py"
    ],
    "brief": "Add the `rules.hooks` section of `harness.yaml`, so that the tests of K02 pass unchanged:\n- `RuleHooksConfig`, with `format`, `check` and `max-fix-rounds`, defaults true, true and 2;\n- the `hooks` field of `RulesConfig`.\n\nThe keys and defaults are Proposed in UC-F7-04 and BR-F7-03, and taken as written by TICKET.md:\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n\nModel the new section exactly on `src/hscaffold/model/config/rule/config.py`:\n- subclass `HarnessSection`;\n- None becomes the default;\n- reject a bool where an int is expected;\n- bounds as `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` ClassVars;\n- one exception per field, grouped in `rule_hooks_config_exceptions.py` and re-exported in a sorted `__all__`.\n\nAdd `SERulesConfigInvalidHooks` to `rules_config_exceptions.py` and to its package `__init__`.\n\nFollow AGENT.md: Pydantic models, Exceptions and Docstrings (every attribute and constant under `Attributes:`). Models never log (D37).\n\nInterface (the tests and the code meet on it): 1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)\nHarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.\n- SECTION: ClassVar[str] = \"rules.hooks\"\n- FIX_ROUNDS_MIN: ClassVar[int] = 0\n- FIX_ROUNDS_MAX: ClassVar[int] = 10\n- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.\n- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.\n- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.\n- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode=\"before\".\n- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.\n\n2) hscaffold.model.config.rule.config.RulesConfig gains one field:\n- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.\n- Its validator validate_hooks (mode=\"before\"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.\n- The other fields of RulesConfig are unchanged.\n\n3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.\n\nThe Python field is `fix_rounds`, with an explicit alias `max-fix-rounds` (`Field(alias=\"max-fix-rounds\")`), so harness.yaml keeps the key UC-F7-04 names while the bounds `FIX_ROUNDS_MIN` and `FIX_ROUNDS_MAX` pass the unit-names rule, which reads a leading `MAX_` as a misplaced bound. Never change a convention scanner (tests/convention/): a rule a scanner refuses is met by the design.",
    "done_when": "`uv run pytest tests/model/config -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/model/config` and `uv run mypy src/hscaffold` pass.",
    "interface": "1) hscaffold.model.config.rule.hook.config.RuleHooksConfig(HarnessSection)\nHarnessSection is hscaffold.model.config.harness_section.HarnessSection, subclassed as RulesConfig does, so the keys are kebab-case.\n- SECTION: ClassVar[str] = \"rules.hooks\"\n- FIX_ROUNDS_MIN: ClassVar[int] = 0\n- FIX_ROUNDS_MAX: ClassVar[int] = 10\n- format: bool = True. Key format. Only a bool is accepted. None becomes the default. Anything else raises SERuleHooksConfigInvalidFormat.\n- check: bool = True. Key check. Same rule, raises SERuleHooksConfigInvalidCheck.\n- fix_rounds: int = 2. Key max-fix-rounds. An int that is not a bool, within [FIX_ROUNDS_MIN, FIX_ROUNDS_MAX]. None becomes the default. Anything else raises SERuleHooksConfigInvalidFixRounds.\n- Validators are named validate_format, validate_check and validate_max_fix_rounds, with mode=\"before\".\n- Exceptions, in hscaffold.model.config.rule.hook.exception (file rule_hooks_config_exceptions.py, re-exported in a sorted __all__): SEInvalidRuleHooksConfigException(SEInvalidHarnessConfigException) first, then SERuleHooksConfigInvalidCheck, SERuleHooksConfigInvalidFormat and SERuleHooksConfigInvalidFixRounds. SEInvalidHarnessConfigException is imported from hscaffold.model.config.harness.config.exception.\n\n2) hscaffold.model.config.rule.config.RulesConfig gains one field:\n- hooks: RuleHooksConfig = Field(default_factory=RuleHooksConfig). Key hooks.\n- Its validator validate_hooks (mode=\"before\"): None becomes RuleHooksConfig(). A mapping or a RuleHooksConfig is kept for Pydantic to validate. Anything else raises SERulesConfigInvalidHooks.\n- The other fields of RulesConfig are unchanged.\n\n3) hscaffold.model.config.rule.exception gains SERulesConfigInvalidHooks(SEInvalidRulesConfigException), in rules_config_exceptions.py, exported in the sorted __all__.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Rules module: hook errors, Hook base, event reader and hook-set file",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/rule/exception/hook_errors.py",
      "src/hscaffold/module/rule/exception/__init__.py",
      "src/hscaffold/module/rule/hook/__init__.py",
      "src/hscaffold/module/rule/hook/hook.py",
      "src/hscaffold/module/rule/hook/event/__init__.py",
      "src/hscaffold/module/rule/hook/event/reader.py",
      "src/hscaffold/module/rule/hook/set/__init__.py",
      "src/hscaffold/module/rule/hook/set/file.py"
    ],
    "brief": "Implement the base of the rules module's hooks, so that the tests of K03 pass unchanged:\n- the `SEHook*Error` family;\n- the abstract `Hook` class: one class per hook, each reading a `HookEvent` and returning a `HookDecision`, with no knowledge of the tool (I-T13-01);\n- `HookEventReader`, which reads Claude Code's event shape. The adapters' own `read_event` comes later, and the wiring belongs to the adapters (REQ-T13-01).\n- `HookSetFile`, which reads each language pack's `hook/hook-set.yaml` beside the pack's module, as the setup module reads a pack's `interview.yaml` (`src/hscaffold/module/setup/interview/catalog/fragment/file.py`). It finds the installed packs through `Registry` (I-T01-03).\n\nRules (AGENT.md):\n- Classes that log store their own logger as their last argument.\n- Log at ERROR just before each raise, with lazy arguments.\n- Never log an event's values or a secret (REQ-T13-02, AC 5): log only keys, paths and counts.\n- Open files with `encoding=\"utf-8\"`, and use `yaml.safe_load`.\n- Write messages as cause and action sentences: use the `exception-and-log-messages` skill.\n- No module-level code, and a Google docstring with Args, Returns and Raises on every method.\n- The error family subclasses `SEError`, like `rule_errors.py`, one family per file, re-exported in the sorted `__all__` of `module/rule/exception/__init__.py`.\n\nSpecifications:\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md (POSIX relative paths on every system)\n\nInterface (the tests and the code meet on it): 1) hscaffold.module.rule.exception, file hook_errors.py\nOne family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).\n- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.\n- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.\n- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.\n- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.\nSEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.\n\n2) hscaffold.module.rule.hook.hook.Hook(ABC)\nThe base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).\n- NAME: ClassVar[HookName]\n- __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\nImports:\n- HookName: hscaffold.model.rule.hook.enums\n- HookEvent: hscaffold.model.rule.hook.event.event\n- HookDecision: hscaffold.model.rule.hook.decision.decision\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config\n\n3) hscaffold.module.rule.hook.event.reader.HookEventReader\n- __init__(self, logger: Optional[Logger] = None) -> None\n- read(self, name: HookName, raw: str, tool: str) -> HookEvent\n  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.\n  - cwd must be a non-empty string.\n  - paths: the edited file, made relative to cwd and written in POSIX form (\"src/app.py\"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].\n  - agent_id is kept when it is a non-empty string, else None.\n  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).\n  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.\n\n4) hscaffold.module.rule.hook.set.file.HookSetFile\n- FOLDER: ClassVar[str] = \"hook\"\n- FILE_NAME: ClassVar[str] = \"hook-set.yaml\"\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().\n- load(self, path: Path) -> HookSet\n  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.\n  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.\n- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]\n  - Reads <folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.\n  - Returns None when there is no such file.\n  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.\n- installed(self) -> List[HookSet]\n  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.\n  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.",
    "done_when": "`uv run pytest tests/module/rule/hook/event tests/module/rule/hook/set tests/module/rule/exception -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "1) hscaffold.module.rule.exception, file hook_errors.py\nOne family, re-exported in the sorted __all__ of src/hscaffold/module/rule/exception/__init__.py. Each is built as SE*(cause: str, action: str).\n- SEHookError(SEError): EXIT_CODE ExitCode.FAILURE. Base of every error of the hooks.\n- SEHookEventUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. The event a tool sent cannot be read.\n- SEHookSetUnreadableError(SEHookError): EXIT_CODE ExitCode.FAILURE. A pack's hook-set.yaml cannot be read or is invalid.\n- SEHookUnknownError(SEHookError): EXIT_CODE ExitCode.USAGE (2). The hook name is not in the catalogue.\nSEError is imported from hscaffold.exception, and ExitCode from hscaffold.exception.enums.\n\n2) hscaffold.module.rule.hook.hook.Hook(ABC)\nThe base of every hook class (I-T13-01: one class per hook, reading a HookEvent and returning a HookDecision).\n- NAME: ClassVar[HookName]\n- __init__(self, logger: Optional[Logger] = None) -> None\n- @abstractmethod async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\nImports:\n- HookName: hscaffold.model.rule.hook.enums\n- HookEvent: hscaffold.model.rule.hook.event.event\n- HookDecision: hscaffold.model.rule.hook.decision.decision\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config\n\n3) hscaffold.module.rule.hook.event.reader.HookEventReader\n- __init__(self, logger: Optional[Logger] = None) -> None\n- read(self, name: HookName, raw: str, tool: str) -> HookEvent\n  - raw is the JSON the tool wrote on stdin, in Claude Code's shape: cwd, hook_event_name, tool_name, tool_input.file_path or tool_input.notebook_path, agent_id.\n  - cwd must be a non-empty string.\n  - paths: the edited file, made relative to cwd and written in POSIX form (\"src/app.py\"). A relative file path is taken as relative to cwd. A path outside cwd, or no file, gives [].\n  - agent_id is kept when it is a non-empty string, else None.\n  - The result is HookEvent(name=name, tool=tool, cwd=cwd, paths=..., agent_id=...).\n  - Raises SEHookEventUnreadableError when raw is not JSON, is not a JSON object, or has no cwd string. The error logs only the event's shape (its keys), never its values.\n\n4) hscaffold.module.rule.hook.set.file.HookSetFile\n- FOLDER: ClassVar[str] = \"hook\"\n- FILE_NAME: ClassVar[str] = \"hook-set.yaml\"\n- __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None. Registry is hscaffold.registry.registry.Registry. None means a new Registry().\n- load(self, path: Path) -> HookSet\n  - Reads the YAML file as UTF-8, a mapping with kebab-case keys, into hscaffold.model.language.pack.hook.set.set.HookSet.\n  - Raises SEHookSetUnreadableError when the file is missing or unreadable, the YAML is invalid, the top is not a mapping, or the model is invalid (SEInvalidModelException or ValidationError). The cause names the file.\n- of_pack(self, pack: Type[LanguagePack]) -> Optional[HookSet]\n  - Reads <folder of the module that defines pack>/hook/hook-set.yaml. LanguagePack is hscaffold.pack.pack.LanguagePack.\n  - Returns None when there is no such file.\n  - Raises SEHookSetUnreadableError when the file is there but cannot be loaded.\n- installed(self) -> List[HookSet]\n  - Returns the set of every language pack the registry names (RegistryKind.LANGUAGE_PACK from hscaffold.model.registry.enums, in Registry.names order), for each pack that has one, loading the class with Registry.get.\n  - A pack that fails to load, or whose set is unreadable, is skipped with a WARNING log.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "READMEs of model/rule and model/config",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/rule/README.md",
      "src/hscaffold/model/rule/.graphify/",
      "src/hscaffold/model/config/README.md",
      "src/hscaffold/model/config/.graphify/"
    ],
    "brief": "Update the READMEs of `src/hscaffold/model/rule/` and `src/hscaffold/model/config/` for the models this ticket adds, following the `readme` skill (`.claude/skills/readme/`, TKT-29).\n\nWhat changed:\n- In `model/rule`, the hook contract of I-T13-01: `HookName`, `HookVerdict`, `HookEvent` and `HookDecision` in `model/rule/hook/`. Also mention, as the pack data the rules module reads, `HookFormatter`, `HookCheck` and `HookSet` in `model/language/pack/hook/`.\n- In `model/config`, the `rules.hooks` section (`format`, `check`, `max-fix-rounds`, default 2) in `model/config/rule/hook/`.\n\nUpdate the prose of how it works, the Mermaid diagram and the layout tree. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nDo not touch `src/hscaffold/model/README.md` or `src/hscaffold/README.md`: they are container READMEs that the run redraws.\n\nSpecifications:\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n\nWrite in plain British English, without em dashes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/rule` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/config` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Python pack hook set as pack data",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/pack/python/hook/hook-set.yaml"
    ],
    "brief": "Write the Python pack's hook set: the data of its formatter and of its layer checks, read by the rules module. The pack declares its hooks as data, so a language is added by a pack and never by changing the engine (REQ-T02-01).\n\nWrite the YAML exactly as the pinned interface lists it, with kebab-case keys (D38), single-quoted regular expressions and the commands as lists, never one shell string.\n\nWhere the values come from:\n- The commands are the pack's own toolchain commands (`PythonPack.TOOLCHAINS['default']`: uv, ruff, mypy, pytest) with `{file}` or `{files}` added.\n- The cost classes follow `PythonPack.HEAVY_COMMANDS`.\n- The formatter's `needs` follows the source project's `.claude/hooks/formatters.json`.\n\nAdd no Python file. Do not change `python.py`: its `hook_commands` stays as it is.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n\nInterface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light",
    "done_when": "`uv run pytest tests/pack/python -n 2` passes, including `tests/pack/python/hook/test_set.py`. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "TypeScript pack hook set as pack data",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11"
    ],
    "files": [
      "src/hscaffold/pack/typescript/hook/hook-set.yaml"
    ],
    "brief": "Write the TypeScript pack's hook set: the data of its formatter and of its layer checks, read by the rules module. The pack declares its hooks as data, so a language is added by a pack and never by changing the engine (REQ-T02-01).\n\nWrite the YAML exactly as the pinned interface lists it, with kebab-case keys (D38), single-quoted regular expressions and the commands as lists.\n\nWhere the values come from:\n- The commands are the pack's own: Prettier and ESLint from `TypeScriptToolchain.hooks_of`, and `pnpm run typecheck` from `PNPM_COMMANDS`, with `{file}` or `{files}` added.\n- The extensions are `TypeScriptToolchain.EXTENSIONS`.\n- The cost classes follow `PNPM_COMMANDS`.\n- The formatter's `needs` follows the source project's `.claude/hooks/formatters.json`.\n\nAdd no Python file. Do not change `toolchain.py` or `pack.py`.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): pack data.\n- BR-F7-03 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md).\n- REQ-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md).\n\nInterface (the tests and the code meet on it): Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light",
    "done_when": "`uv run pytest tests/pack/typescript -n 2` passes, including `tests/pack/typescript/hook/test_set.py`. `uv run pytest tests/convention -n 2` passes.",
    "interface": "Pack data files, read by hscaffold.module.rule.hook.set.file.HookSetFile:\n- HookSetFile has FOLDER = \"hook\" and FILE_NAME = \"hook-set.yaml\".\n- of_pack(pack: Type[LanguagePack]) -> Optional[HookSet] reads <folder of the pack's module>/hook/hook-set.yaml.\n- load(path: Path) -> HookSet raises SEHookSetUnreadableError.\n- The files load into hscaffold.model.language.pack.hook.set.set.HookSet:\n  - pack: str;\n  - formatters: List[HookFormatter], each with name, pattern, command and needs;\n  - checks: List[HookCheck], each with name, pattern, command, needs and cost_class (key cost-class, a CostClass of hscaffold.model.language.pack.enums).\n- The pack classes are hscaffold.pack.python.python.PythonPack and hscaffold.pack.typescript.pack.TypeScriptPack.\n- FormatEditedHook is hscaffold.module.rule.hook.format.edited.FormatEditedHook(sets: Optional[List[HookSet]] = None). Its async decide(event: HookEvent, settings: RuleHooksConfig) -> HookDecision always gives verdict allow. It runs the first matching formatter in event.cwd, with \"{file}\" replaced by the relative POSIX path. HookEvent is hscaffold.model.rule.hook.event.event.HookEvent(name, tool, cwd, paths, agent_id), and RuleHooksConfig is hscaffold.model.config.rule.hook.config.RuleHooksConfig().\n\nFile src/hscaffold/pack/python/hook/hook-set.yaml, with pack: python.\n- formatters:\n  - name \"ruff format\", pattern '\\.py$', command [uv, run, ruff, format, \"{file}\"], needs [pyproject.toml]\n- checks, in this order:\n  - name \"ruff check\", pattern '\\.py$', command [uv, run, ruff, check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"ruff format check\", pattern '\\.py$', command [uv, run, ruff, format, --check, \"{files}\"], needs [pyproject.toml], cost-class light\n  - name \"mypy\", pattern '\\.py$', command [uv, run, mypy, \"{files}\"], needs [pyproject.toml], cost-class heavy\n  - name \"pytest collect\", pattern '(^|/)tests/.+\\.py$', command [uv, run, pytest, --collect-only, -q, \"{files}\"], needs [pyproject.toml], cost-class heavy\n\nFile src/hscaffold/pack/typescript/hook/hook-set.yaml, with pack: typescript.\n- formatters:\n  - name \"prettier\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --write, \"{file}\"], needs [package.json, node_modules/.bin/prettier]\n- checks, in this order:\n  - name \"eslint\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, eslint, \"{files}\"], needs [package.json], cost-class light\n  - name \"prettier check\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, exec, prettier, --check, \"{files}\"], needs [package.json, node_modules/.bin/prettier], cost-class light\n  - name \"typecheck\", pattern '\\.(ts|tsx|mts|cts|vue)$', command [pnpm, run, typecheck], needs [package.json], cost-class light",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Format-edited hook in module/rule/hook/format",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/format/__init__.py",
      "src/hscaffold/module/rule/hook/format/edited.py"
    ],
    "brief": "Implement `FormatEditedHook`, the format step of UC-F7-04, in the ticket's folder `src/hscaffold/module/rule/hook/format/`, so that the tests of K04 pass unchanged.\n\nWhat it does:\n- finds the first formatter of the packs' hook sets whose pattern matches the edited file;\n- checks that the files it needs exist;\n- runs it on that file only, through `FixedCommandFactory`: one `AsyncRunnable` per run, built only by its factory, an argument list and never a shell (AGENT.md, Lifecycle and factories);\n- never fails: every outcome is ALLOW (BR-F7-03).\n\nKeep the file's bytes before the run, and write them back when the formatter fails or times out (UC flow 3b: the file is left as it is).\n\nLogging (AGENT.md, Logging):\n- INFO for a file formatted;\n- WARNING for a missing tool, a missing need, a failed formatter or a timeout;\n- DEBUG for no match;\n- lazy arguments, and never the formatter's output in a log line.\n\nUse `asyncio.wait_for` for the time limit. `FixedCommand.close`, run by `execute`, kills the process.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 1 to 3, flows 2a, 3a and 3b, and the 120 s format limit.\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 2, 5 and 6.\n- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED\n- TIMEOUT_S: ClassVar[int] = 120\n- TAIL_LINES: ClassVar[int] = 20\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nThe verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:\n- settings.format is False, or event.paths is empty: no message, nothing run.\n- Each path of event.paths is relative to root = Path(event.cwd).\n- A file that does not exist is skipped with no message.\n- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).\n- A needs path missing under root gives the message \"<formatter name> skipped: <need> is missing, <path> was not formatted.\" and nothing runs.\n- Otherwise the formatter's command runs, with each \"{file}\" in an item replaced by the path, in root:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();\n  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);\n  - the result is read from command.result (FixedCommandResult with exit_code and output).\n- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives \"<argv[0]> is not installed, <path> was not formatted.\"\n- A timeout gives \"<formatter name> timed out after <TIMEOUT_S> s on <path>.\" and the file's bytes are restored.\n- A non-zero exit gives one message, \"<formatter name> failed on <path>:\" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.\n- Exit 0 gives no message (logged at INFO).\n\nModels used:\n- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.",
    "done_when": "`uv run pytest tests/module/rule/hook/format -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "hscaffold.module.rule.hook.format.edited.FormatEditedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName], __init__(self, logger: Optional[Logger] = None) and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME: ClassVar[HookName] = HookName.FORMAT_EDITED\n- TIMEOUT_S: ClassVar[int] = 120\n- TAIL_LINES: ClassVar[int] = 20\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() (hscaffold.module.rule.hook.set.file) is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nThe verdict is always HookVerdict.ALLOW (BR-F7-03). Behaviour:\n- settings.format is False, or event.paths is empty: no message, nothing run.\n- Each path of event.paths is relative to root = Path(event.cwd).\n- A file that does not exist is skipped with no message.\n- The formatter used is the first HookFormatter, over the sets in order and the formatters in order, whose pattern finds a match with re.search in the POSIX path. When none matches, there is no message and nothing runs (flow 2a).\n- A needs path missing under root gives the message \"<formatter name> skipped: <need> is missing, <path> was not formatted.\" and nothing runs.\n- Otherwise the formatter's command runs, with each \"{file}\" in an item replaced by the path, in root:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, root).create();\n  - awaited as command.execute() inside asyncio.wait_for(..., TIMEOUT_S);\n  - the result is read from command.result (FixedCommandResult with exit_code and output).\n- SEFixedCommandUnstartable (hscaffold.orchestrator.exception) gives \"<argv[0]> is not installed, <path> was not formatted.\"\n- A timeout gives \"<formatter name> timed out after <TIMEOUT_S> s on <path>.\" and the file's bytes are restored.\n- A non-zero exit gives one message, \"<formatter name> failed on <path>:\" then a newline and the last TAIL_LINES lines of the output. The file's bytes, read before the run, are written back.\n- Exit 0 gives no message (logged at INFO).\n\nModels used:\n- HookSet and HookFormatter: hscaffold.model.language.pack.hook.set.set and hscaffold.model.language.pack.hook.formatter.formatter. Fields: pack, formatters, checks; and name, pattern, command, needs.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields: name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields: verdict, messages.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields: format, check, fix_rounds.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Check-touched hook: worker change, fix rounds and layer checks",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/check/__init__.py",
      "src/hscaffold/module/rule/hook/check/change.py",
      "src/hscaffold/module/rule/hook/check/round.py",
      "src/hscaffold/module/rule/hook/check/touched.py"
    ],
    "brief": "Implement the check step of UC-F7-04, so that the tests of K05 pass unchanged:\n- `WorkerChange` finds the worker's linked worktree and the files it changed, through the orchestrator's `GitProcess`;\n- `FixRound` counts the rounds in a file of the worker's git dir, as the source project's TKT-13 hook does;\n- `CheckTouchedHook` runs, in the worker's own worktree and never a clean tree, the light layer checks of the packs' hook sets whose pattern matches a changed file. It returns the failures to the agent at most `rules.hooks.max-fix-rounds` times, then lets the worker go so that the verifier decides.\n\nRules:\n- A missing tool or a missing need is a note, never a failure (BR-F7-03).\n- A heavy check is not run and is noted as left to the verifier (flow 6b: hooks have no heavy-work slot yet).\n- Run every command through `FixedCommandFactory`: one `AsyncRunnable` per run, built only by its factory, an argument list and never a shell.\n- Bound each command with `asyncio.wait_for`.\n- Log lazily: INFO for checks run, WARNING for notes and failures, DEBUG for decisions, and never a command's output.\n\nSpecifications:\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): main flow 4 to 8, flows 5a, 6a to 6d.\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- REQ-T13-02 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md): AC 4, the 300 s limit of check-touched.\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n\nInterface (the tests and the code meet on it): 1) hscaffold.module.rule.hook.check.change.WorkerChange\n- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().\n- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]\n  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.\n  - Returns None in a main checkout and outside Git.\n  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.\n- async changed_paths(self, top: Path) -> List[str]\n  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).\n\n2) hscaffold.module.rule.hook.check.round.FixRound\n- FILE_NAME: ClassVar[str] = \"hscaffold-check-touched-rounds\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- count(self) -> int. Returns 0 when the file is missing or unreadable.\n- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.\n- reset(self) -> None. Removes the file, missing_ok.\n\n3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME = HookName.CHECK_TOUCHED\n- TIMEOUT_S: ClassVar[int] = 300\n- TAIL_LINES: ClassVar[int] = 20\n- FIX_MESSAGE: ClassVar[str] = \"Fix these failures within the files of your task, or report the task as blocked.\"\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nBehaviour:\n- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.\n- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.\n- A needs path missing under top: note \"<check name> skipped: <need> is missing.\", not run.\n- cost_class == CostClass.HEAVY: note \"<check name> left to the verifier: no heavy-work slot for hooks.\", not run.\n- Otherwise the command runs, with an item exactly \"{files}\" replaced by the matched paths, in top:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();\n  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);\n  - the result is read from command.result.\n- SEFixedCommandUnstartable: note \"<argv[0]> is not installed, <check name> was not run.\" This is never a failure.\n- A timeout: note \"<check name> timed out after <TIMEOUT_S> s.\"\n- A non-zero exit: failure \"<check name> failed:\" then a newline and the last TAIL_LINES lines of the output.\n\nVerdict:\n- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.\n- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then \"Checks still failing (<names joined by ', '>): the verifier will report them.\"\n- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.\n\nModels used:\n- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.\n- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.\n- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config. Tests call the hook's coroutines through `asyncio.run` in ordinary `def` tests, as tests/runnable/ does: never an `async def` test, a conftest.py hook that runs coroutines, or a test plugin.",
    "done_when": "`uv run pytest tests/module/rule/hook/check -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "1) hscaffold.module.rule.hook.check.change.WorkerChange\n- __init__(self, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None. GitProcess is hscaffold.orchestrator.worktree.process.process.GitProcess. None means GitProcess().\n- async worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]\n  - Returns (top, git_dir), both resolved, when cwd is inside a linked worktree, that is when the git dir differs from the common git dir.\n  - Returns None in a main checkout and outside Git.\n  - Returns None when Git is missing or fails (SEWorktreeGitFailedError), with a WARNING log.\n- async changed_paths(self, top: Path) -> List[str]\n  - Returns the sorted POSIX paths, relative to top, that the worker changed and did not delete: files changed in the working tree against the index, and untracked files (git status --porcelain -z --untracked-files=all).\n\n2) hscaffold.module.rule.hook.check.round.FixRound\n- FILE_NAME: ClassVar[str] = \"hscaffold-check-touched-rounds\"\n- __init__(self, git_dir: Path, logger: Optional[Logger] = None) -> None\n- count(self) -> int. Returns 0 when the file is missing or unreadable.\n- advance(self) -> int. Writes count() + 1 to git_dir / FILE_NAME as UTF-8, and returns it.\n- reset(self) -> None. Removes the file, missing_ok.\n\n3) hscaffold.module.rule.hook.check.touched.CheckTouchedHook(Hook)\nHook is hscaffold.module.rule.hook.hook.Hook, an ABC with NAME: ClassVar[HookName] and the abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n\nAttributes:\n- NAME = HookName.CHECK_TOUCHED\n- TIMEOUT_S: ClassVar[int] = 300\n- TAIL_LINES: ClassVar[int] = 20\n- FIX_MESSAGE: ClassVar[str] = \"Fix these failures within the files of your task, or report the task as blocked.\"\n\nMethods:\n- __init__(self, sets: Optional[List[HookSet]] = None, change: Optional[WorkerChange] = None, logger: Optional[Logger] = None) -> None. When sets is None, HookSetFile().installed() is read at the first decide.\n- async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n\nBehaviour:\n- settings.check is False, or WorkerChange.worktree(Path(event.cwd)) is None: HookVerdict.ALLOW, no message.\n- Each HookCheck of the sets is taken in order. matched = the changed paths its pattern finds with re.search. When matched is empty, the check is not run, so a change of documentation only runs nothing.\n- A needs path missing under top: note \"<check name> skipped: <need> is missing.\", not run.\n- cost_class == CostClass.HEAVY: note \"<check name> left to the verifier: no heavy-work slot for hooks.\", not run.\n- Otherwise the command runs, with an item exactly \"{files}\" replaced by the matched paths, in top:\n  - built with hscaffold.orchestrator.fixed.command.factory.factory.FixedCommandFactory(argv, top).create();\n  - awaited as execute() inside asyncio.wait_for(TIMEOUT_S);\n  - the result is read from command.result.\n- SEFixedCommandUnstartable: note \"<argv[0]> is not installed, <check name> was not run.\" This is never a failure.\n- A timeout: note \"<check name> timed out after <TIMEOUT_S> s.\"\n- A non-zero exit: failure \"<check name> failed:\" then a newline and the last TAIL_LINES lines of the output.\n\nVerdict:\n- No failure: FixRound(git_dir).reset(), then ALLOW with the notes.\n- Failures and FixRound(git_dir).count() >= settings.fix_rounds: ALLOW with the notes, then \"Checks still failing (<names joined by ', '>): the verifier will report them.\"\n- Otherwise: FixRound(git_dir).advance(), then REPORT with the notes, one message per failure, then FIX_MESSAGE.\n\nModels used:\n- HookSet, HookCheck (fields name, pattern, command, needs, cost_class) and CostClass: hscaffold.model.language.pack.hook.set.set, hscaffold.model.language.pack.hook.check.check and hscaffold.model.language.pack.enums.\n- HookEvent (name, tool, cwd, paths, agent_id), HookDecision (verdict, messages), HookName and HookVerdict: hscaffold.model.rule.hook.\n- RuleHooksConfig (format, check, fix_rounds): hscaffold.model.config.rule.hook.config.",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "Hook flow: dispatch, settings, fail open and exit codes",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/flow.py"
    ],
    "brief": "Implement `HookFlow`, the module that `hscaffold hook <name>` calls, so that the tests of K06 pass unchanged.\n\nWhat it does:\n- lists the hooks;\n- refuses an unknown name with `SEHookUnknownError`, exit 2, listing the known hooks (REQ-T13-01, AC 5);\n- reads the event from the standard input, and fails open on an unreadable event (REQ-T13-02, AC 3);\n- loads `rules.hooks` from the project's `harness.yaml`. A missing or invalid file gives the defaults with a WARNING, because a hook never fails;\n- runs the hook's `decide` with `asyncio.run`;\n- writes the decision's messages on stderr, and maps the verdict to the exit code: allow 0, report or refuse 2 (I-T13-01).\n\nIt holds no tool knowledge beyond the reader.\n\nRules (AGENT.md):\n- The logger is the last constructor argument.\n- Log at ERROR just before the raise, with lazy arguments.\n- Never log an event's values.\n- Write to the streams it was given, never with `print`.\n- Write messages as cause and action sentences.\n\nSpecifications:\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n- UC-F7-04 (docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): flow 1a.\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n\nInterface (the tests and the code meet on it): hscaffold.module.rule.hook.flow.HookFlow\n\nAttributes:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- MODULE: ClassVar[str] = \"rules\"\n\nMethods:\n- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None\n  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.\n- names(self) -> List[str]. The sorted names of the hooks: [\"check-touched\", \"format-edited\"] by default.\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n\nBehaviour of answer, in order:\n- show_list: writes one line per hook, \"<name>  <MODULE>\", to out, reads nothing, and returns ExitCode.SUCCESS.\n- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.\n- Otherwise:\n  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).\n  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).\n  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):\n     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;\n     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;\n     - config.rules is None: RuleHooksConfig();\n     - else config.rules.hooks.\n  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.\n  5. Each message of decision.messages is written to err, followed by \"\\n\".\n  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.\n\nTypes used:\n- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.\n- FormatEditedHook: hscaffold.module.rule.hook.format.edited.\n- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.\n- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.\n- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.",
    "done_when": "`uv run pytest tests/module/rule/hook -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/module/rule` and `uv run mypy src/hscaffold` pass.",
    "interface": "hscaffold.module.rule.hook.flow.HookFlow\n\nAttributes:\n- CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- MODULE: ClassVar[str] = \"rules\"\n\nMethods:\n- __init__(self, hooks: Optional[List[Hook]] = None, reader: Optional[HookEventReader] = None, source: Optional[TextIO] = None, out: Optional[TextIO] = None, err: Optional[TextIO] = None, logger: Optional[Logger] = None) -> None\n  - Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout and sys.stderr.\n- names(self) -> List[str]. The sorted names of the hooks: [\"check-touched\", \"format-edited\"] by default.\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n\nBehaviour of answer, in order:\n- show_list: writes one line per hook, \"<name>  <MODULE>\", to out, reads nothing, and returns ExitCode.SUCCESS.\n- name is None, or not one of names(): raises SEHookUnknownError. Its cause names the hook asked for and lists every known hook, and its action says to use one of them. Exit code 2.\n- Otherwise:\n  1. Reads source whole, then calls HookEventReader().read(HookName(name), raw, tool).\n  2. SEHookEventUnreadableError: WARNING log, ExitCode.SUCCESS, no hook run (fail open).\n  3. Settings come from Path(event.cwd) / CONFIG_FILE, through hscaffold.config.harness_config_file.HarnessConfigFile().load(path):\n     - SEHarnessFileError (hscaffold.config.exception) or SEInvalidHarnessConfigException (hscaffold.model.config.harness.config.exception): RuleHooksConfig() with a WARNING;\n     - config.modules.rules is False: ExitCode.SUCCESS, no hook run;\n     - config.rules is None: RuleHooksConfig();\n     - else config.rules.hooks.\n  4. decision = asyncio.run(hook.decide(event, settings)) for the hook whose NAME.value == name.\n  5. Each message of decision.messages is written to err, followed by \"\\n\".\n  6. Returns ExitCode.SUCCESS for HookVerdict.ALLOW, and ExitCode.USAGE (2, the blocking code Claude Code reads) for REPORT and REFUSE.\n\nTypes used:\n- Hook: hscaffold.module.rule.hook.hook.Hook. ABC with NAME: ClassVar[HookName], __init__(self, logger=None) and abstract async decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision.\n- HookEventReader: hscaffold.module.rule.hook.event.reader. Its read(name: HookName, raw: str, tool: str) -> HookEvent raises SEHookEventUnreadableError.\n- FormatEditedHook: hscaffold.module.rule.hook.format.edited.\n- CheckTouchedHook: hscaffold.module.rule.hook.check.touched.\n- SEHookUnknownError and SEHookEventUnreadableError: hscaffold.module.rule.exception.\n- ExitCode: hscaffold.exception.enums. SUCCESS 0, USAGE 2.\n- HookName and HookVerdict: hscaffold.model.rule.hook.enums.\n- HookEvent: hscaffold.model.rule.hook.event.event. Fields name, tool, cwd, paths, agent_id.\n- HookDecision: hscaffold.model.rule.hook.decision.decision. Fields verdict, messages.\n- RuleHooksConfig: hscaffold.model.config.rule.hook.config. Fields format, check, fix_rounds. RulesConfig has the field hooks.",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "READMEs of the Python and TypeScript packs and of pack/",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/pack/python/README.md",
      "src/hscaffold/pack/python/.graphify/",
      "src/hscaffold/pack/typescript/README.md",
      "src/hscaffold/pack/typescript/.graphify/",
      "src/hscaffold/pack/README.md",
      "src/hscaffold/pack/.graphify/"
    ],
    "brief": "Update the READMEs of `src/hscaffold/pack/python/`, `src/hscaffold/pack/typescript/` and `src/hscaffold/pack/` (which holds the `LanguagePack` interface in `pack.py`, so it is no container) for the hook sets this ticket adds as pack data. Follow the `readme` skill (`.claude/skills/readme/`, TKT-29).\n\nCover:\n- Each pack's `hook/hook-set.yaml`: its formatter (ruff format, or Prettier), the files it needs, and its layer checks with their cost classes. Light checks run in the check-touched hook, and heavy ones are left to the verifier.\n- In `pack/README.md`, how a pack declares its hooks: name, a pattern on the path, the command with `{file}` or `{files}`, the files it needs, and the cost class. Say that the rules module reads the file beside the pack's module, with no engine change (REQ-T02-01).\n\nUpdate the diagrams and the layout trees. Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`.\n\nSpecifications:\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n\nWrite in plain British English, without em dashes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack/python`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack/typescript` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/pack` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "hscaffold hook command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K16"
    ],
    "files": [
      "src/hscaffold/command/hook/__init__.py",
      "src/hscaffold/command/hook/hook.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Implement `HookCommand`, the command class of `hscaffold hook <name>` (Q10's proposed name), and register it in `HscaffoldCommand.application()`, so that the tests of K07 pass unchanged.\n\nWhy `command/hook/hook.py` and not `command/hook.py`: `src/hscaffold/command/` already holds five Python files (`hscaffold.py`, `lifecycle.py`, `uninstall.py`, `upgrade.py`, `doctor.py`). The class goes in a sub-folder, as `command/rule/rule.py` does (AGENT.md, five files a folder).\n\nRules from the Harness-Scaffold section of AGENT.md:\n- Typer is imported only in `command/`.\n- The command class holds no branch, loop, `try`, `with` or comprehension: it calls `HookFlow` and leaves with its exit code through `LifecycleCommand._leave`.\n- Nothing reads `sys.argv`.\n- The command runs through the `hscaffold` binary on every system, with no shell script (NFR-PLAT-01, TICKET AC 7).\n\nModel it on `src/hscaffold/command/rule/rule.py` and `src/hscaffold/command/doctor.py`.\n\nSpecifications:\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md\n- I-T13-01 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md): `--tool` and `--mode`.\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md\n\nInterface (the tests and the code meet on it): 1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)\nLifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.\n\nAttributes:\n- NAME: ClassVar[str] = \"hook\"\n- HELP: ClassVar[str] = \"Run a hook of the catalogue, with the AI tool's event on the standard input.\"\n- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]\n\nMethods:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- callback(self) -> Callable[..., None]. Returns self.hook.\n- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option(\"--list\", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option(\"--tool\", help=HookCommand.TOOL_HELP)] = \"claude\", mode: Annotated[str, typer.Option(\"--mode\", help=HookCommand.MODE_HELP)] = \"local\") -> None\n  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).\n\n2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).\n\n3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow\n- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.\n- names(self) -> List[str]. Returns [\"check-touched\", \"format-edited\"].\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n  - show_list: one line per hook, \"<name>  rules\", on stdout, and SUCCESS.\n  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.\n  - An unreadable event: SUCCESS.\n  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).\n  - format-edited always gives ALLOW.\n  - check-touched outside a linked Git worktree gives ALLOW.",
    "done_when": "`uv run pytest tests/command -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold` pass. `echo '{}' | uv run hscaffold hook format-edited` exits 0.",
    "interface": "1) hscaffold.command.hook.hook.HookCommand(LifecycleCommand)\nLifecycleCommand is hscaffold.command.lifecycle.LifecycleCommand. Its inherited register(app) does app.command(name=self.NAME, help=self.HELP)(self.callback()), and its _leave(ctx, code: ExitCode) exits with the code.\n\nAttributes:\n- NAME: ClassVar[str] = \"hook\"\n- HELP: ClassVar[str] = \"Run a hook of the catalogue, with the AI tool's event on the standard input.\"\n- NAME_HELP, LIST_HELP, TOOL_HELP, MODE_HELP: ClassVar[str]\n\nMethods:\n- __init__(self, logger: Optional[Logger] = None) -> None\n- callback(self) -> Callable[..., None]. Returns self.hook.\n- hook(self, ctx: typer.Context, name: Annotated[Optional[str], typer.Argument(help=HookCommand.NAME_HELP)] = None, show_list: Annotated[bool, typer.Option(\"--list\", help=HookCommand.LIST_HELP)] = False, tool: Annotated[str, typer.Option(\"--tool\", help=HookCommand.TOOL_HELP)] = \"claude\", mode: Annotated[str, typer.Option(\"--mode\", help=HookCommand.MODE_HELP)] = \"local\") -> None\n  - It holds no branch, loop, try, with or comprehension: it logs at DEBUG, then calls self._leave(ctx, HookFlow().answer(name, show_list, tool, mode)).\n\n2) hscaffold.command.hscaffold.HscaffoldCommand.application() calls HookCommand().register(app).\n\n3) The module the command calls: hscaffold.module.rule.hook.flow.HookFlow\n- __init__(self, hooks=None, reader=None, source=None, out=None, err=None, logger=None). Defaults: [FormatEditedHook(), CheckTouchedHook()], HookEventReader(), sys.stdin, sys.stdout, sys.stderr.\n- names(self) -> List[str]. Returns [\"check-touched\", \"format-edited\"].\n- answer(self, name: Optional[str], show_list: bool, tool: str, mode: str) -> ExitCode\n  - show_list: one line per hook, \"<name>  rules\", on stdout, and SUCCESS.\n  - An unknown or missing name: raises SEHookUnknownError (hscaffold.module.rule.exception, EXIT_CODE ExitCode.USAGE = 2), whose cause lists the known hooks. ErrorReport.guard turns it into exit code 2.\n  - An unreadable event: SUCCESS.\n  - Otherwise the hook's decision: its messages go to stderr. ALLOW gives SUCCESS (0), and REPORT or REFUSE give ExitCode.USAGE (2).\n  - format-edited always gives ALLOW.\n  - check-touched outside a linked Git worktree gives ALLOW.",
    "wave": 6
  },
  {
    "id": "K19",
    "title": "README of module/rule for the hooks",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/rule/README.md",
      "src/hscaffold/module/rule/.graphify/"
    ],
    "brief": "Update `src/hscaffold/module/rule/README.md` for the hooks this ticket adds in `module/rule/hook/`, following the `readme` skill (`.claude/skills/readme/`, TKT-29).\n\nCover:\n- the `Hook` base;\n- `HookEventReader`;\n- `HookSetFile`, which reads each pack's `hook/hook-set.yaml`;\n- `FormatEditedHook`, which formats the edited file only and never fails on a missing tool (BR-F7-03);\n- `CheckTouchedHook`, which runs the light checks of the layers touched in the worker's worktree, at most `max-fix-rounds` times, with heavy checks left to the verifier;\n- `HookFlow`, with its exit codes;\n- the `SEHook*Error` family.\n\nAdd:\n- a Mermaid flowchart of the two hooks;\n- the `harness.yaml` keys `rules.hooks.format`, `rules.hooks.check` and `rules.hooks.max-fix-rounds`;\n- how an AI tool runs `hscaffold hook format-edited` and `hscaffold hook check-touched`.\n\nRedraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/rule`. Do not touch `src/hscaffold/module/README.md`, a container README.\n\nSpecifications:\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- BR-F7-03: docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- REQ-T13-02: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-02-one-hook-contract-for-every-ai-coding-tool.md\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n\nWrite in plain British English, without em dashes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K20",
    "title": "README of command for hscaffold hook",
    "agent": "doc-writer",
    "depends_on": [
      "K17"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/"
    ],
    "brief": "Update `src/hscaffold/command/README.md` for the new `hscaffold hook <name>` command (`command/hook/hook.py`, `HookCommand`), following the `readme` skill (`.claude/skills/readme/`, TKT-29).\n\nCover:\n- usage: `hscaffold hook format-edited`, `hscaffold hook check-touched`, `--list`, `--tool` and `--mode`;\n- the event on the standard input;\n- the exit codes: 0 to allow, 2 to send failures back or for an unknown hook;\n- that it holds no logic and calls `HookFlow` of the rules module;\n- that it runs the same on Windows, macOS and Linux through the binary, with no shell script (NFR-PLAT-01).\n\nUpdate the command list, the diagram and the layout tree. Redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.\n\nSpecifications:\n- REQ-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md\n- I-T13-01: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/interfaces/i-t13-01-hook-contract.md\n- UC-F7-04: docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md\n- NFR-PLAT-01: docs/specs/05-non-functional/platforms.md\n\nWrite in plain British English, without em dashes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
