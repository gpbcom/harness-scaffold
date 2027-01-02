# 🎫 T6.13: Every harness command a skill of each AI coding tool

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
- [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md)
- [📌 REQ-T13-08: The whole AI tool folder is set up by the engine](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📌 REQ-T08-07: An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)
<!-- /ticket:specs -->

## 📑 Summary

T6.13 makes every harness command a person runs into a skill of each chosen AI coding tool (REQ-T13-10, D40). The work comes in five parts. First, a catalogue of harness commands in the `harness-commands` section of `conf/app.yaml`, with its Pydantic models in `model/core/skill/` and its reader in `core/skill/`. Second, one shared skill template per person command in `conf/templates/adapter/ai/command/`. Third, command methods on `AiToolAdapter` that pick the form a tool offers (a skill, a custom command, or a reported gap) and add the command skills to each adapter's files, with small overrides in the Claude Code, Codex, common-layer and Cursor adapters. Fourth, a `CommandSkillCheck` in `engine/skill/` that names each missing or broken command skill. Fifth, the READMEs. Six test-writer tasks open wave 1: the models, the catalogue reader and its content, the adapters' command skills, running a skill against a stand-in hscaffold, the check, and the end-to-end generation. The implementers depend on them, and doc-writers close the plan.

## 🧐 Assumptions

- The roadmap row places the templates in `src/hscaffold/extension/adapter/ai/<tool>/templates/skills/`, but the repository layout (Proposed) and the existing skill templates are in `src/hscaffold/conf/templates/adapter/ai/<tool>/`. The most conservative option is to follow the repository layout and the existing templates.
- No page lists the catalogue of harness commands. The most conservative option is every command of `hscaffold` that P5 and P6 give a person (ticket, board, publish, branch and release, and the claim commands of P6), with the plan naming each one, and `init`, `adopt` and the install left out.
- The skill names are Proposed: they follow the command and its action in kebab-case, as `tickets-approve <refs>` for `hscaffold ticket approve <refs>`. Skills that already exist under other names are kept, so that today's behaviour is unchanged.
- The tool folder paths of REQ-T13-09 are Proposed and are checked again when the ticket is planned.
- Cursor and Grok Build are served by the one `cursor` adapter, and Antigravity CLI and Gemini CLI each keep their own, while [Q14](../../specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is open.
- The catalogue of harness commands is one `harness-commands` section of the packaged `src/hscaffold/conf/app.yaml`, as AGENT.md gives one section of `app.yaml` per catalogue (D38). The list of person commands is taken from the commands `src/hscaffold/command/` registers today (ticket, board, claim), and `init`, `adopt` and the install of hscaffold are its terminal commands (D40).
- The skill names are kebab-case, built from the command group and its action (`tickets-approve`, `board-release`, `claim-take`), after the source project's `.claude/rules/command-skills.json` (D40). `board-show` names the bare `hscaffold board` command.
- The commands that ask a confirmation are `ticket plan`, `ticket approve`, `ticket run` and `release`. Their skills ask the person in the chat and never pass `--yes` (REQ-T08-07).
- One shared skill template per person command lives in `src/hscaffold/conf/templates/adapter/ai/command/`. Every adapter renders it at its own skills path, instead of keeping one copy per adapter.
- The `cursor` adapter serves Cursor and Grok Build while Q14 stays open, so it writes two copies of each command skill, in `.cursor/skills/` and `.grok/skills/` (REQ-T13-09).
- A tool with no skills falls back to custom commands. A tool with neither reports a `SKILLS` lack through `lacks()` (REQ-T05-07), and the check adds no problem for it.
- `CommandSkillCheck` is written in `engine/skill/` but not wired into `hscaffold doctor`, because `module/lifecycle/` and its README are held by T7.05. Wiring it in is left to a later ticket.
- `src/hscaffold/conf/README.md` is held by no other open ticket (planner facts), so the doc-writer task K16 updates it for the new catalogue section and the new templates owner.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K09](#k09) | 2 of 2 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 5 of 5 |
| 6 | [K16](#k16), [K17](#k17) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the harness command models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the catalogue reader and its content | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the command skills each adapter renders | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |
| 1 | [K04](#k04) Tests of a command skill run with a stand-in hscaffold | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of the check of the command skills | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Test of the command skills in a generated harness | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |
| 2 | [K07](#k07) The harness command models | 🐍 implementer | [K01](#k01) | [K08](#k08), [K16](#k16) |
| 2 | [K09](#k09) The skill template of each harness command | 🐍 implementer | [K04](#k04) | [K10](#k10), [K16](#k16) |
| 3 | [K08](#k08) The catalogue of harness commands and its reader | 🐍 implementer | [K02](#k02), [K07](#k07) | [K10](#k10), [K16](#k16) |
| 4 | [K10](#k10) Command skills in the base AI tool adapter | 🐍 implementer | [K03](#k03), [K06](#k06), [K08](#k08), [K09](#k09) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |
| 5 | [K11](#k11) Command skills in the Claude Code adapter | 🐍 implementer | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |
| 5 | [K12](#k12) Command skills in the Codex adapter | 🐍 implementer | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |
| 5 | [K13](#k13) Command skills in the common layer adapter | 🐍 implementer | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |
| 5 | [K14](#k14) Command skills for Cursor and Grok Build | 🐍 implementer | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |
| 5 | [K15](#k15) The check of the command skills of the AI tool folder | 🐍 implementer | [K05](#k05), [K10](#k10) | [K16](#k16) |
| 6 | [K16](#k16) READMEs of the new skill packages and of conf | 📝 doc-writer | [K07](#k07), [K08](#k08), [K09](#k09), [K15](#k15) | none |
| 6 | [K17](#k17) READMEs of the AI tool adapters | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the harness command models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the catalogue reader and its content"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the command skills each adapter renders"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of a command skill run with a stand-in hscaffold"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the check of the command skills"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Test of the command skills in a generated harness"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>The harness command models"]:::implementer
    K09["K09 · 🐍 implementer<br/>The skill template of each harness command"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>The catalogue of harness commands and its reader"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Command skills in the base AI tool adapter"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Command skills in the Claude Code adapter"]:::implementer
    K12["K12 · 🐍 implementer<br/>Command skills in the Codex adapter"]:::implementer
    K13["K13 · 🐍 implementer<br/>Command skills in the common layer adapter"]:::implementer
    K14["K14 · 🐍 implementer<br/>Command skills for Cursor and Grok Build"]:::implementer
    K15["K15 · 🐍 implementer<br/>The check of the command skills of the AI tool folder"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>READMEs of the new skill packages and of conf"]:::doc_writer
    K17["K17 · 📝 doc-writer<br/>READMEs of the AI tool adapters"]:::doc_writer
  end
  K01 --> K07
  K04 --> K09
  K02 --> K08
  K07 --> K08
  K03 --> K10
  K06 --> K10
  K08 --> K10
  K09 --> K10
  K03 --> K11
  K06 --> K11
  K10 --> K11
  K03 --> K12
  K06 --> K12
  K10 --> K12
  K03 --> K13
  K06 --> K13
  K10 --> K13
  K03 --> K14
  K06 --> K14
  K10 --> K14
  K05 --> K15
  K10 --> K15
  K07 --> K16
  K08 --> K16
  K09 --> K16
  K15 --> K16
  K10 --> K17
  K11 --> K17
  K12 --> K17
  K13 --> K17
  K14 --> K17
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the harness command models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/core/skill/command/test_command.py`
- `tests/model/core/skill/command/test_enums.py`
- `tests/model/core/skill/catalog/test_catalog.py`

**Done when:** `uv run pytest tests/model/core/skill -n 2` is collected and fails only because the `hscaffold.model.core.skill` modules do not exist yet, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the two Pydantic models of the catalogue of harness commands and of their enum, before the code exists. They are the data REQ-T13-10 needs: every command a person runs, its skill name in kebab-case and whether it asks a confirmation. They also mark which commands are terminal commands, as D40 says (AC6).

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md "Tests" and "Pydantic models".

- `test_command.py`: one `TestHarnessCommand` class with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add tests for these rules: a person command with no words is refused with `SEHarnessCommandNoWords`, a name that is not kebab-case is refused, and `line()` gives `hscaffold ticket approve` for the words `ticket`, `approve`, and `hscaffold` for no words.
- `test_enums.py`: one `TestEnums` class covering `CommandKind`'s members and values.
- `test_catalog.py`: one `TestHarnessCommandCatalog` class with the six model tests. Also test that two commands with one name are refused with `SEHarnessCommandCatalogDuplicateName`, and that `person_commands()`, `terminal_commands()` and `find()` keep catalogue order and return `None` for an unknown name.

Assert the specific exception each time. Use no mocks. The tests must fail now, because the modules are missing.

Interface (the tests and the code meet on it): Module hscaffold.model.core.skill.command.enums:
- @unique class CommandKind(StrEnum): PERSON = "person" (a command a person runs, rendered as a skill); TERMINAL = "terminal" (a command that runs before any skill exists, never a skill).

Module hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):
- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file
- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.

Module hscaffold.model.core.skill.command.command:
- class HarnessCommand(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - NAME_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
  - WORD_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"
  - EXECUTABLE: ClassVar[str] = "hscaffold"
  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.
  - words: List[str] = []. The words after hscaffold, such as ["ticket", "approve"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.
  - arguments: str = "". The usage of the arguments shown to the person, such as "&lt;refs>". Stripped, may be empty. None becomes "". Raises SEHarnessCommandInvalidArguments when it is not a str.
  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.
  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.
  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.
  - @model_validator(mode="after"): a PERSON command with no words raises SEHarnessCommandNoWords.
  - def line(self) -> str: "hscaffold" followed by the words, joined by single spaces ("hscaffold ticket approve"), or "hscaffold" alone when there are no words.

Module hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):
- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file
- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.

Module hscaffold.model.core.skill.catalog.catalog:
- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.
  - @model_validator(mode="after"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.
  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.
  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.
  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.

### <a id="k02"></a>K02: Tests of the catalogue reader and its content

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/core/skill/catalog/test_catalog.py`
- `tests/core/skill/catalog/test_registration.py`
- `tests/core/skill/exception/test_skill_errors.py`
- `docs/tickets/T6.13/PLAN.md`

**Done when:** `uv run pytest tests/core/skill -n 2` is collected and fails only because `hscaffold.core.skill` and the `harness-commands` section do not exist yet, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `HarnessCommandCatalogFile`, which reads the catalogue of harness commands from the `harness-commands` section of the packaged `conf/app.yaml`. Also test the content of that catalogue.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC5 of the requirement), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), and AGENT.md "Tests".

- `test_catalog.py`, one `TestHarnessCommandCatalogFile` class:
  - The packaged catalogue reads into a `HarnessCommandCatalog` whose person commands are exactly the ones listed in the interface, in that order, with their words, arguments and `confirms` flags.
  - `init`, `adopt` and `install` are its terminal commands (TICKET.md AC6).
  - An `AppConfigFile` built on a temporary `app.yaml` with no `harness-commands` section, with a section that is not a list, or with an invalid command, makes `read()` raise `SESkillCatalogInvalid`.
- `test_registration.py`, one `TestRegistration` class: every person command's words name a command that `HscaffoldCommand().application()` registers. Resolve them through `typer.main.get_command` and click's group `get_command`, word by word. A catalogue entry for a command that does not exist must fail this test.
- `test_skill_errors.py`, one `TestSkillErrors` class: `SESkillCatalogInvalid` subclasses `SESkillError`, which subclasses `SEError`.

The tests must fail now.

Interface (the tests and the code meet on it): Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):
- class SESkillError(SEError): the base of the errors met while reading the harness commands.
- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.

Module hscaffold.core.skill.catalog.catalog:
- class HarnessCommandCatalogFile
  - SECTION: ClassVar[str] = "harness-commands"
  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.
  - def read(self) -> HarnessCommandCatalog. Reads app.section("harness-commands"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=&lt;that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.

Models it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = "", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = "person", TERMINAL = "terminal").

The content of the harness-commands section, in this order (name: words; arguments; confirms):
- person tickets-open: [ticket, open]; ""; false
- person tickets-plan: [ticket, plan]; ""; true
- person tickets-approve: [ticket, approve]; "&lt;refs>"; true
- person tickets-run: [ticket, run]; ""; true
- person board-show: [board]; ""; false
- person board-create: [board, create]; ""; false
- person board-publish: [board, publish]; ""; false
- person board-branches: [board, branches]; ""; false
- person board-prune: [board, prune]; ""; false
- person board-release: [release]; "[&lt;version>]"; true
- person claim-take: [claim, take]; "&lt;tickets>"; false
- person claim-handover: [claim, handover]; "&lt;ticket> --to &lt;person>"; false
- person claim-release: [claim, release]; "&lt;ticket>"; false
- person claim-idle: [claim, idle]; ""; false
- terminal init: [init]; ""; false
- terminal adopt: [adopt]; ""; false
- terminal install: []; ""; false (the install of hscaffold itself)

Every entry has a one-sentence summary.

### <a id="k03"></a>K03: Tests of the command skills each adapter renders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/skill/test_form.py`
- `tests/contract/ai/skill/test_lack.py`
- `tests/contract/ai/skill/test_template.py`
- `tests/contract/ai/skill/fake/command_tool.py`
- `tests/contract/ai/skill/fake/bare_tool.py`

**Done when:** `uv run pytest tests/contract/ai/skill/test_form.py tests/contract/ai/skill/test_lack.py tests/contract/ai/skill/test_template.py -n 2` is collected and fails only on the missing command methods, catalogue and templates, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the contract tests of the command skills that every AI coding tool adapter renders: REQ-T13-10, the form a tool offers when it has no skills, and the gap reported when it has neither skills nor custom commands (REQ-T05-07).

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Copy the shape of the neighbouring tests in `tests/contract/ai/` (`conftest.py`, `fake/`, `common/test_lack.py`).

- `test_form.py`, one `TestForm` class, parametrised over the shipped adapters: Claude Code, Codex, Gemini, Cursor, Antigravity and the common layer of `extension/adapter/ai/common/md.py`.
  - `command_form()` is `FileKind.SKILL`.
  - `files(config, AiToolScope.PROJECT)` holds, for each person command, the specs of `command_files`, and every path is unique.
  - Cursor gives two copies per command, `.cursor/skills/<name>/SKILL.md` and `.grok/skills/<name>/SKILL.md`. Claude Code gives `.claude/skills/<name>/SKILL.md`.
  - `command_paths(command, scope)` equals the paths of `command_files(scope)` for that command.
  - The skills that exist today (`board`, `interview`, `release`, `rule-add`, `hscaffold`, `ticket-plan`, `ticket-run`, where an adapter has them) are still listed, unchanged.
- `test_lack.py`, one `TestLack` class:
  - `fake/command_tool.py` is an adapter with `COMMANDS` and no `SKILLS`. Its `command_form()` is `FileKind.COMMAND` and its command files are of the command kind.
  - `fake/bare_tool.py` is an adapter with neither. Its `command_form()` is `None`, `command_files` and `command_templates` are empty, and `lacks()` holds a `SKILLS` lack whose message names its display name.
  - Each fake class subclasses `AiToolAdapter`, one class per file.
- `test_template.py`, one `TestTemplate` class: for every shipped adapter, every template id of `command_files` is the id of one template in `templates()`, and its path is an existing file.

The tests must fail now.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k04"></a>K04: Tests of a command skill run with a stand-in hscaffold

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/skill/run/test_run.py`
- `tests/contract/ai/skill/run/test_confirmation.py`
- `tests/contract/ai/skill/run/stand_in_hscaffold.py`
- `tests/contract/ai/skill/run/skill_line.py`
- `tests/contract/ai/skill/run/conftest.py`
- `tests/contract/ai/skill/run/line.py`

**Done when:** `uv run pytest tests/contract/ai/skill/run -n 2` is collected and fails only on the missing catalogue and templates, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests that run each command skill against a stand-in `hscaffold` (TICKET.md AC2, AC3 and AC7), on Windows, macOS and Linux.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC2 and AC3), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md (REQ-T08-07), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08: a script becomes a one-line call to hscaffold).

- `stand_in_hscaffold.py` holds one helper class, `StandInHscaffold`. It writes into a temporary folder an `hscaffold` executable that records its arguments and its working folder in a JSON file, prints a fixed output line, and exits with a code the test sets. On POSIX it is a script whose shebang is `sys.executable`, made executable. On Windows it is `hscaffold.cmd`, calling `sys.executable` on a script with `%*`.
- `skill_line.py` holds one helper class, `SkillLine`. It takes the rendered text of a skill and finds its single fenced `shell` block holding one line that starts with `hscaffold`. It replaces the `<arguments>` placeholder with `shlex.split` of the given arguments and returns the argument list.
- `conftest.py` holds the fixtures: the catalogue, a project folder, and a PATH with the stand-in first. Run the command with `subprocess.run`, through `shutil.which("hscaffold", path=...)`, in the project folder.
- `test_run.py`, one `TestRun` class. For every person command of the packaged catalogue, render its template `src/hscaffold/conf/templates/adapter/ai/command/<name>.md` through the existing `TemplateRenderer` and a sample `HarnessConfig` (reuse the fixtures of `tests/contract/ai/conftest.py`). Then check:
  - The line runs `hscaffold <words>` followed by the given arguments, passed through unchanged. With the arguments `P2`, tickets-approve records `["ticket", "approve", "P2"]`.
  - The recorded working folder is the project folder.
  - The output is what the stand-in printed.
  - The exit code is the stand-in's (0, then 3).
- `test_confirmation.py`, one `TestConfirmation` class:
  - The skill of every command whose `confirms` is true holds the confirmation paragraph of the interface. The others do not.
  - No shell line holds `--yes`.
  - The rendered skill keeps the `name:` of its front matter equal to the command's name.

The tests must fail now, because the templates and the catalogue are missing.

Interface (the tests and the code meet on it): Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:

1. Front matter: a line "---", then "name: &lt;name>", then "description: &lt;the command's summary, without its full stop> for {{ project.name }}.", then "---".
2. A blank line, then: "Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:"
3. A fenced block opened by &#96;&#96;&#96;shell, holding the single line "hscaffold &lt;words joined by spaces> &lt;arguments>" (for example "hscaffold ticket approve &lt;arguments>"), then the closing fence. The line never holds --yes.
4. The line: "Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise."
5. Only when the command's confirms is true, the paragraph: "When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them."

The catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str ("hscaffold ticket approve").

The person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].

### <a id="k05"></a>K05: Tests of the check of the command skills

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/engine/skill/test_check.py`
- `tests/engine/skill/conftest.py`

**Done when:** `uv run pytest tests/engine/skill -n 2` is collected and fails only because `hscaffold.engine.skill.check` does not exist yet, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `CommandSkillCheck`, the check of the AI tool folder. It fails on a person's command that has no skill in a chosen tool, and names the command and the tool (TICKET.md AC4).

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC4), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07: a clean installation prints nothing), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07).

`conftest.py` builds a sample `HarnessConfig` with Claude Code and Codex chosen at the project scope (reuse the existing config fixtures of `tests/contract/ai/` or `tests/engine/`). It also builds a project folder where, for each person command, every path of `adapter.command_paths(command, AiToolScope.PROJECT)` holds a file whose text contains `command.line()`.

`test_check.py`, one `TestCommandSkillCheck` class, using the real `AdapterLookup`:
- A clean folder gives `[]`.
- A catalogue built with one more person command that has no file gives a problem naming that command's `line()` and the tool's display name, for each chosen tool.
- A skill file removed by hand gives one problem naming the command and the tool.
- A skill file that does not run its command gives a problem naming it.
- The problems come sorted.

The test must fail now.

Interface (the tests and the code meet on it): Module hscaffold.engine.skill.check:
- class CommandSkillCheck
  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.
  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]
    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).
    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading "~/".
    - A missing file gives f"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}."
    - A file whose text does not contain command.line() gives f"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}."
    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().
    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.

It builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).

### <a id="k06"></a>K06: Test of the command skills in a generated harness

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/skill/test_generation.py`

**Done when:** `uv run pytest tests/contract/ai/skill/test_generation.py -n 2` is collected and fails only on the missing command skills, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the end-to-end test of TICKET.md AC1. In a sample project with every AI coding tool chosen, when the harness is generated, each person command of the catalogue has its skill in each tool's folder, and each is a managed file listed in the manifest.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC1), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09).

Copy the way an existing test generates a project with the real pipeline, such as `tests/contract/ai/common/test_upgrade.py` or the tests of `module/setup/generation/`. Change no source file and no other test.

One `TestGeneration` class:
- Choose Claude Code, Codex, Gemini, Cursor, Antigravity and the common layer at the project scope.
- Generate.
- For each tool and each person command of `HarnessCommandCatalogFile().read()`, every path of `adapter.command_paths(command, AiToolScope.PROJECT)` exists, holds `command.line()`, and is an entry of the manifest written by the generation.
- If the pipeline cannot choose a tool in the sample, record why in the test's docstring and keep the others.

The test must fail now.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k07"></a>K07: The harness command models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/skill/__init__.py`
- `src/hscaffold/model/core/skill/command/__init__.py`
- `src/hscaffold/model/core/skill/command/command.py`
- `src/hscaffold/model/core/skill/command/enums.py`
- `src/hscaffold/model/core/skill/command/exception/__init__.py`
- `src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py`
- `src/hscaffold/model/core/skill/catalog/__init__.py`
- `src/hscaffold/model/core/skill/catalog/catalog.py`
- `src/hscaffold/model/core/skill/catalog/exception/__init__.py`
- `src/hscaffold/model/core/skill/catalog/exception/harness_command_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/core/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/skill` and `uv run ruff check src/hscaffold/model/core/skill` report nothing.

**Brief:**

Write the Pydantic models of the catalogue of harness commands, `HarnessCommand` and `HarnessCommandCatalog`, with their enum and their grouped exceptions. Follow the interface exactly. The tests of K01 are already written.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md "Models (D37)", "Pydantic models", "Exceptions" and "Messages".

The models import only `hscaffold.model` and `hscaffold.core.exception` and never log. Every field has `Field(description=...)` and a `validate_<field>` validator with `mode="before"` that raises its own exception, with `Invalid <field>: {value!r}.` then `Must be ...`. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.model.core.skill.command.enums:
- @unique class CommandKind(StrEnum): PERSON = "person" (a command a person runs, rendered as a skill); TERMINAL = "terminal" (a command that runs before any skill exists, never a skill).

Module hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):
- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file
- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.

Module hscaffold.model.core.skill.command.command:
- class HarnessCommand(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - NAME_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
  - WORD_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"
  - EXECUTABLE: ClassVar[str] = "hscaffold"
  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.
  - words: List[str] = []. The words after hscaffold, such as ["ticket", "approve"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.
  - arguments: str = "". The usage of the arguments shown to the person, such as "&lt;refs>". Stripped, may be empty. None becomes "". Raises SEHarnessCommandInvalidArguments when it is not a str.
  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.
  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.
  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.
  - @model_validator(mode="after"): a PERSON command with no words raises SEHarnessCommandNoWords.
  - def line(self) -> str: "hscaffold" followed by the words, joined by single spaces ("hscaffold ticket approve"), or "hscaffold" alone when there are no words.

Module hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):
- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file
- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.

Module hscaffold.model.core.skill.catalog.catalog:
- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True)
  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.
  - @model_validator(mode="after"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.
  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.
  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.
  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.

### <a id="k09"></a>K09: The skill template of each harness command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K10](#k10), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/ai/command/tickets-open.md`
- `src/hscaffold/conf/templates/adapter/ai/command/tickets-plan.md`
- `src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md`
- `src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-show.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-create.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-publish.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-branches.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-prune.md`
- `src/hscaffold/conf/templates/adapter/ai/command/board-release.md`
- `src/hscaffold/conf/templates/adapter/ai/command/claim-take.md`
- `src/hscaffold/conf/templates/adapter/ai/command/claim-handover.md`
- `src/hscaffold/conf/templates/adapter/ai/command/claim-release.md`
- `src/hscaffold/conf/templates/adapter/ai/command/claim-idle.md`

**Done when:** Every file listed exists in the format of the interface, `uv run pytest tests/contract/ai/skill/run -n 2` passes once the catalogue of K08 is in, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the skill template of every person command of the catalogue, one Markdown file per command, in exactly the format of the interface. Each skill passes its arguments through, runs `hscaffold <words>` in the project's folder, shows the output, and lets the exit code decide whether it reports a failure. The four commands that confirm ask in the chat.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08: a script becomes a one-line call to hscaffold), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md (REQ-T08-07), docs/specs/03-technical/repository-layout.md (templates in conf/templates/&lt;owner>/).

- Each description reuses the summary of the command in the catalogue, written by K08.
- Write plain British English with no em dash.
- Use no template variable but `{{ project.name }}`.
- The `<arguments>` placeholder and the fenced `shell` block are what the tests of K04 read.

The catalogue is read by the tests from `conf/app.yaml`, which belongs to K08. If its section is missing when you run the tests, report it in blocked_by and do not write it. Do not touch the tests.

Interface (the tests and the code meet on it): Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:

1. Front matter: a line "---", then "name: &lt;name>", then "description: &lt;the command's summary, without its full stop> for {{ project.name }}.", then "---".
2. A blank line, then: "Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:"
3. A fenced block opened by &#96;&#96;&#96;shell, holding the single line "hscaffold &lt;words joined by spaces> &lt;arguments>" (for example "hscaffold ticket approve &lt;arguments>"), then the closing fence. The line never holds --yes.
4. The line: "Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise."
5. Only when the command's confirms is true, the paragraph: "When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them."

The catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str ("hscaffold ticket approve").

The person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].

### <a id="k08"></a>K08: The catalogue of harness commands and its reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K10](#k10), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`
- `src/hscaffold/core/skill/__init__.py`
- `src/hscaffold/core/skill/catalog/__init__.py`
- `src/hscaffold/core/skill/catalog/catalog.py`
- `src/hscaffold/core/skill/exception/__init__.py`
- `src/hscaffold/core/skill/exception/skill_errors.py`

**Done when:** `uv run pytest tests/core/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/core/skill` and `uv run ruff check src/hscaffold/core/skill` report nothing.

**Brief:**

Add the `harness-commands` section to `src/hscaffold/conf/app.yaml`: one catalogue, the commands of the interface in that order, with kebab-case keys (D38). Then write `HarnessCommandCatalogFile`, which reads and validates that section, and the `SESkillError` family. The tests of K02 are already written.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40: init, adopt and the install stay terminal commands), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md "Data names (D38)", "Exceptions", "Loggers" and "Logging".

Read the section through `AppConfigFile.section` in `core/config/app/file.py`. Each summary is one plain British English sentence that says what the command does, taken from its Typer help text in `src/hscaffold/command/`. Leave every other section of `app.yaml` unchanged. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):
- class SESkillError(SEError): the base of the errors met while reading the harness commands.
- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.

Module hscaffold.core.skill.catalog.catalog:
- class HarnessCommandCatalogFile
  - SECTION: ClassVar[str] = "harness-commands"
  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.
  - def read(self) -> HarnessCommandCatalog. Reads app.section("harness-commands"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=&lt;that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.

Models it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = "", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = "person", TERMINAL = "terminal").

The content of the harness-commands section, in this order (name: words; arguments; confirms):
- person tickets-open: [ticket, open]; ""; false
- person tickets-plan: [ticket, plan]; ""; true
- person tickets-approve: [ticket, approve]; "&lt;refs>"; true
- person tickets-run: [ticket, run]; ""; true
- person board-show: [board]; ""; false
- person board-create: [board, create]; ""; false
- person board-publish: [board, publish]; ""; false
- person board-branches: [board, branches]; ""; false
- person board-prune: [board, prune]; ""; false
- person board-release: [release]; "[&lt;version>]"; true
- person claim-take: [claim, take]; "&lt;tickets>"; false
- person claim-handover: [claim, handover]; "&lt;ticket> --to &lt;person>"; false
- person claim-release: [claim, release]; "&lt;ticket>"; false
- person claim-idle: [claim, idle]; ""; false
- terminal init: [init]; ""; false
- terminal adopt: [adopt]; ""; false
- terminal install: []; ""; false (the install of hscaffold itself)

Every entry has a one-sentence summary.

### <a id="k10"></a>K10: Command skills in the base AI tool adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K06](#k06), [K08](#k08), [K09](#k09) | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/tool.py`
- `tests/extension/adapter/ai/tool/catalog_ai_tool.py`
- `docs/technical/interfaces/ai-tool.md`
- `tests/contract/ai/common/test_md.py`
- `tests/contract/ai/common/test_upgrade.py`
- `tests/contract/ai/headless/test_unavailable.py`
- `tests/extension/adapter/ai/antigravity/surface/test_surfaces.py`
- `tests/extension/adapter/ai/antigravity/templates/test_generation.py`
- `tests/extension/adapter/ai/antigravity/test_files.py`
- `tests/extension/adapter/ai/claude/claude/test_files.py`
- `tests/extension/adapter/ai/codex/test_files.py`
- `tests/extension/adapter/ai/cursor/surface/test_surfaces.py`
- `tests/extension/adapter/ai/cursor/templates/test_catalog.py`
- `tests/extension/adapter/ai/cursor/templates/test_generation.py`
- `tests/extension/adapter/ai/cursor/test_files.py`
- `tests/extension/adapter/ai/cursor/test_headless.py`
- `tests/extension/adapter/ai/gemini/surface/test_surfaces.py`
- `tests/extension/adapter/ai/gemini/templates/test_generation.py`
- `tests/extension/adapter/ai/gemini/test_files.py`

**Done when:** The Gemini, Antigravity and fake-adapter cases of `uv run pytest tests/contract/ai/skill/test_form.py tests/contract/ai/skill/test_lack.py tests/contract/ai/skill/test_template.py -n 2` pass, `uv run pytest tests/contract/ai -n 2` shows no new failure besides the adapter cases left to K11 to K14, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/extension/adapter/ai/tool.py` reports nothing.

**Brief:**

Extend `AiToolAdapter` in `src/hscaffold/extension/adapter/ai/tool.py`, following the interface:
- It reads the catalogue of harness commands once.
- It picks the form the tool offers: a skill, otherwise a custom command, otherwise none.
- It gives the templates, file specs and paths of the command skills.
- `files()` appends them, and `lacks()` reports the gap of a tool with neither form.
- It has a default public `templates()` that returns the command templates, so that Gemini and Antigravity, which do not override it, get them unchanged.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md "Class layout", "Logging" and "Typing".

The adapter still writes no file. Reading the packaged catalogue is like `catalog()` reading the provider catalogue. Keep every existing file spec and template as it is.

The tests of K03 for Claude Code, Codex, the common layer and Cursor pass only once K11 to K14 are done. Here, make the Gemini, Antigravity and fake-adapter cases pass. If an existing test elsewhere counts an adapter's exact files and now fails, report it in blocked_by with its path rather than changing it. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k11"></a>K11: Command skills in the Claude Code adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`

**Done when:** The Claude Code cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/claude -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/claude` reports nothing.

**Brief:**

Make `ClaudeCodeAdapter.templates()` return its own templates, sorted by id as today, followed by `command_templates()`, so that each harness command's skill renders at `.claude/skills/<name>/SKILL.md`. Change nothing else. The existing skills `board`, `interview`, `release` and `rule-add` stay as they are.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09). Update the class docstring. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k12"></a>K12: Command skills in the Codex adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/codex/codex.py`

**Done when:** The Codex cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/codex -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/codex` reports nothing.

**Brief:**

Make the Codex adapter's `templates()` return the templates of its `_entries()`, as today, followed by `command_templates()`, so that each harness command's skill renders at `.agents/skills/<name>/SKILL.md`. Change nothing else. Its existing skills and its lack of custom commands stay as they are.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC1 names Codex), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09). Update the class docstring. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k13"></a>K13: Command skills in the common layer adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/common/md.py`

**Done when:** The common layer cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/contract/ai/common -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/common` reports nothing.

**Brief:**

Make the common layer adapter's `templates()` in `src/hscaffold/extension/adapter/ai/common/md.py` return its own templates, as today, followed by `command_templates()`, so that any tool with no adapter gets each harness command's skill at `.agents/skills/<name>/SKILL.md`. Change nothing else. Its existing skills stay as they are.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Update the class docstring. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k14"></a>K14: Command skills for Cursor and Grok Build

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K06](#k06), [K10](#k10) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/cursor/cursor.py`

**Done when:** The Cursor cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/cursor -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/cursor` reports nothing.

**Brief:**

The one `cursor` adapter serves Cursor and Grok Build (TICKET.md assumption, Q14 open). Give it two copies of each harness command's skill:
- Override `_command_names(command)` to return `cursor-<name>` and `grok-<name>`.
- Teach `_target_path` to place a skill named `cursor-<name>` at `.cursor/skills/<name>/SKILL.md` and one named `grok-<name>` at `.grok/skills/<name>/SKILL.md`, when `PATHS` does not list the name. `PATHS` keeps priority.

The adapter keeps the base `templates()`. Its existing `TEMPLATES` and `PATHS` stay as they are.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09: `.cursor/skills/` and `.grok/skills/`), docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md (Q14). Update the class docstring. Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:
- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = ("adapter", "ai", "command")
- COMMAND_LACK: ClassVar[Tuple[str, str]] = ("The person runs the harness commands in a terminal, as hscaffold &lt;command>.", "{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.")
- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().
- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.
- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.
- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.
- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f"{self.ID}-command-{copy}", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f"{command.name}.md"). [] when command_form() is None.
- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=&lt;the form>, path=self.target_path(&lt;the form>, copy, scope), template=f"{self.ID}-command-{copy}", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.
- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.
- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.
- files(config, scope) returns the existing files followed by command_files(scope).
- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.

Overrides:
- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().
- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f"cursor-{command.name}", f"grok-{command.name}"]. _target_path writes FileKind.SKILL "cursor-&lt;name>" at ".cursor/skills/&lt;name>/SKILL.md" and "grok-&lt;name>" at ".grok/skills/&lt;name>/SKILL.md" when PATHS does not list the name, and PATHS still wins.
- The Gemini and Antigravity adapters keep the base templates() and change nothing.

Catalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/&lt;name>.md.

### <a id="k15"></a>K15: The check of the command skills of the AI tool folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/skill/__init__.py`
- `src/hscaffold/engine/skill/check.py`

**Done when:** `uv run pytest tests/engine/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/skill` and `uv run ruff check src/hscaffold/engine/skill` report nothing.

**Brief:**

Write `CommandSkillCheck` in the new engine feature folder `src/hscaffold/engine/skill/`. For each chosen AI coding tool and scope, it lists every person's command of the catalogue whose skill file is missing or does not run its command. Each problem names the command and the tool. A clean folder gives nothing.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC4), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07), and AGENT.md "Layers (D54)", "Loggers" and "Logging".

The engine layer imports only extension, core and model. Open files with `encoding="utf-8"`. Do not wire the check into `hscaffold doctor`: `module/lifecycle/` and its README are held by T7.05 (see the plan's assumptions). Do not touch the tests.

Interface (the tests and the code meet on it): Module hscaffold.engine.skill.check:
- class CommandSkillCheck
  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.
  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]
    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).
    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading "~/".
    - A missing file gives f"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}."
    - A file whose text does not contain command.line() gives f"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}."
    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().
    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.

It builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).

### <a id="k16"></a>K16: READMEs of the new skill packages and of conf

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K07](#k07), [K08](#k08), [K09](#k09), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/skill/README.md`
- `src/hscaffold/core/skill/README.md`
- `src/hscaffold/engine/skill/README.md`
- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/skill`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/skill`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/skill` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.

**Brief:**

Write the README of each new package and update the README of `conf/`, in the shape of the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.

- `model/core/skill/`: the models of the catalogue of harness commands, their fields, and the person and terminal kinds.
- `core/skill/`: the `harness-commands` section of `conf/app.yaml`, its reader and its errors, and the list of commands with their skill names.
- `engine/skill/`: `CommandSkillCheck`, what it reports and why a tool with no skills reports its gap through `lacks()` instead. Say that it is not yet called by `hscaffold doctor`.
- `conf/README.md` (existing): add the new `harness-commands` catalogue section of `app.yaml` and the new templates owner `templates/adapter/ai/command/`, one skill template per person command. Keep every other section as it is, and update its Mermaid diagram if it lists the sections or the template owners.

For the new READMEs, write `> No code graph: <why>` in place of the graph, since graphs are drawn when the phase ends (TKT-29). Do not touch any `.graphify/` folder or the container READMEs of `model/`, `core/` and `engine/`.

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07), docs/specs/03-technical/repository-layout.md (repository layout: YAML and templates in conf/). Write plain British English with no em dash.

### <a id="k17"></a>K17: READMEs of the AI tool adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/README.md`
- `src/hscaffold/extension/adapter/ai/claude/README.md`
- `src/hscaffold/extension/adapter/ai/codex/README.md`
- `src/hscaffold/extension/adapter/ai/common/README.md`
- `src/hscaffold/extension/adapter/ai/cursor/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/extension/adapter/ai`, `src/hscaffold/extension/adapter/ai/claude`, `src/hscaffold/extension/adapter/ai/codex`, `src/hscaffold/extension/adapter/ai/common` and `src/hscaffold/extension/adapter/ai/cursor`.

**Brief:**

Update the README of the AI tool adapters and of each adapter changed by this ticket, keeping the shape of the `readme` skill.

- `extension/adapter/ai/README.md`: the new command methods of `AiToolAdapter`, the form a tool offers (a skill, a custom command or a reported gap), and the shared templates of `conf/templates/adapter/ai/command/`. Update the Mermaid diagram if it shows the files an adapter lists.
- Claude Code, Codex, the common layer and Cursor: the command skills in their file tables, their paths, and for Cursor the two copies in `.cursor/skills/` and `.grok/skills/`.

Keep every other section as it is. Do not touch any `.graphify/` folder (TKT-29).

Apply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Write plain British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the harness command models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/skill/command/test_command.py",
      "tests/model/core/skill/command/test_enums.py",
      "tests/model/core/skill/catalog/test_catalog.py"
    ],
    "brief": "Write the tests of the two Pydantic models of the catalogue of harness commands and of their enum, before the code exists. They are the data REQ-T13-10 needs: every command a person runs, its skill name in kebab-case and whether it asks a confirmation. They also mark which commands are terminal commands, as D40 says (AC6).\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md \"Tests\" and \"Pydantic models\".\n\n- `test_command.py`: one `TestHarnessCommand` class with the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`). Add tests for these rules: a person command with no words is refused with `SEHarnessCommandNoWords`, a name that is not kebab-case is refused, and `line()` gives `hscaffold ticket approve` for the words `ticket`, `approve`, and `hscaffold` for no words.\n- `test_enums.py`: one `TestEnums` class covering `CommandKind`'s members and values.\n- `test_catalog.py`: one `TestHarnessCommandCatalog` class with the six model tests. Also test that two commands with one name are refused with `SEHarnessCommandCatalogDuplicateName`, and that `person_commands()`, `terminal_commands()` and `find()` keep catalogue order and return `None` for an unknown name.\n\nAssert the specific exception each time. Use no mocks. The tests must fail now, because the modules are missing.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.skill.command.enums:\n- @unique class CommandKind(StrEnum): PERSON = \"person\" (a command a person runs, rendered as a skill); TERMINAL = \"terminal\" (a command that runs before any skill exists, never a skill).\n\nModule hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):\n- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file\n- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.\n\nModule hscaffold.model.core.skill.command.command:\n- class HarnessCommand(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - NAME_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n  - WORD_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9-]*$\"\n  - EXECUTABLE: ClassVar[str] = \"hscaffold\"\n  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.\n  - words: List[str] = []. The words after hscaffold, such as [\"ticket\", \"approve\"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.\n  - arguments: str = \"\". The usage of the arguments shown to the person, such as \"<refs>\". Stripped, may be empty. None becomes \"\". Raises SEHarnessCommandInvalidArguments when it is not a str.\n  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.\n  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.\n  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.\n  - @model_validator(mode=\"after\"): a PERSON command with no words raises SEHarnessCommandNoWords.\n  - def line(self) -> str: \"hscaffold\" followed by the words, joined by single spaces (\"hscaffold ticket approve\"), or \"hscaffold\" alone when there are no words.\n\nModule hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):\n- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file\n- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.\n\nModule hscaffold.model.core.skill.catalog.catalog:\n- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.\n  - @model_validator(mode=\"after\"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.\n  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.\n  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.\n  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.",
    "done_when": "`uv run pytest tests/model/core/skill -n 2` is collected and fails only because the `hscaffold.model.core.skill` modules do not exist yet, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.model.core.skill.command.enums:\n- @unique class CommandKind(StrEnum): PERSON = \"person\" (a command a person runs, rendered as a skill); TERMINAL = \"terminal\" (a command that runs before any skill exists, never a skill).\n\nModule hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):\n- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file\n- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.\n\nModule hscaffold.model.core.skill.command.command:\n- class HarnessCommand(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - NAME_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n  - WORD_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9-]*$\"\n  - EXECUTABLE: ClassVar[str] = \"hscaffold\"\n  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.\n  - words: List[str] = []. The words after hscaffold, such as [\"ticket\", \"approve\"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.\n  - arguments: str = \"\". The usage of the arguments shown to the person, such as \"<refs>\". Stripped, may be empty. None becomes \"\". Raises SEHarnessCommandInvalidArguments when it is not a str.\n  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.\n  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.\n  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.\n  - @model_validator(mode=\"after\"): a PERSON command with no words raises SEHarnessCommandNoWords.\n  - def line(self) -> str: \"hscaffold\" followed by the words, joined by single spaces (\"hscaffold ticket approve\"), or \"hscaffold\" alone when there are no words.\n\nModule hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):\n- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file\n- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.\n\nModule hscaffold.model.core.skill.catalog.catalog:\n- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.\n  - @model_validator(mode=\"after\"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.\n  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.\n  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.\n  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the catalogue reader and its content",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/skill/catalog/test_catalog.py",
      "tests/core/skill/catalog/test_registration.py",
      "tests/core/skill/exception/test_skill_errors.py",
      "docs/tickets/T6.13/PLAN.md"
    ],
    "brief": "Write the tests of `HarnessCommandCatalogFile`, which reads the catalogue of harness commands from the `harness-commands` section of the packaged `conf/app.yaml`. Also test the content of that catalogue.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC5 of the requirement), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), and AGENT.md \"Tests\".\n\n- `test_catalog.py`, one `TestHarnessCommandCatalogFile` class:\n  - The packaged catalogue reads into a `HarnessCommandCatalog` whose person commands are exactly the ones listed in the interface, in that order, with their words, arguments and `confirms` flags.\n  - `init`, `adopt` and `install` are its terminal commands (TICKET.md AC6).\n  - An `AppConfigFile` built on a temporary `app.yaml` with no `harness-commands` section, with a section that is not a list, or with an invalid command, makes `read()` raise `SESkillCatalogInvalid`.\n- `test_registration.py`, one `TestRegistration` class: every person command's words name a command that `HscaffoldCommand().application()` registers. Resolve them through `typer.main.get_command` and click's group `get_command`, word by word. A catalogue entry for a command that does not exist must fail this test.\n- `test_skill_errors.py`, one `TestSkillErrors` class: `SESkillCatalogInvalid` subclasses `SESkillError`, which subclasses `SEError`.\n\nThe tests must fail now.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):\n- class SESkillError(SEError): the base of the errors met while reading the harness commands.\n- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.\n\nModule hscaffold.core.skill.catalog.catalog:\n- class HarnessCommandCatalogFile\n  - SECTION: ClassVar[str] = \"harness-commands\"\n  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.\n  - def read(self) -> HarnessCommandCatalog. Reads app.section(\"harness-commands\"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=<that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.\n\nModels it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = \"\", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = \"person\", TERMINAL = \"terminal\").\n\nThe content of the harness-commands section, in this order (name: words; arguments; confirms):\n- person tickets-open: [ticket, open]; \"\"; false\n- person tickets-plan: [ticket, plan]; \"\"; true\n- person tickets-approve: [ticket, approve]; \"<refs>\"; true\n- person tickets-run: [ticket, run]; \"\"; true\n- person board-show: [board]; \"\"; false\n- person board-create: [board, create]; \"\"; false\n- person board-publish: [board, publish]; \"\"; false\n- person board-branches: [board, branches]; \"\"; false\n- person board-prune: [board, prune]; \"\"; false\n- person board-release: [release]; \"[<version>]\"; true\n- person claim-take: [claim, take]; \"<tickets>\"; false\n- person claim-handover: [claim, handover]; \"<ticket> --to <person>\"; false\n- person claim-release: [claim, release]; \"<ticket>\"; false\n- person claim-idle: [claim, idle]; \"\"; false\n- terminal init: [init]; \"\"; false\n- terminal adopt: [adopt]; \"\"; false\n- terminal install: []; \"\"; false (the install of hscaffold itself)\n\nEvery entry has a one-sentence summary.",
    "done_when": "`uv run pytest tests/core/skill -n 2` is collected and fails only because `hscaffold.core.skill` and the `harness-commands` section do not exist yet, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):\n- class SESkillError(SEError): the base of the errors met while reading the harness commands.\n- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.\n\nModule hscaffold.core.skill.catalog.catalog:\n- class HarnessCommandCatalogFile\n  - SECTION: ClassVar[str] = \"harness-commands\"\n  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.\n  - def read(self) -> HarnessCommandCatalog. Reads app.section(\"harness-commands\"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=<that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.\n\nModels it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = \"\", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = \"person\", TERMINAL = \"terminal\").\n\nThe content of the harness-commands section, in this order (name: words; arguments; confirms):\n- person tickets-open: [ticket, open]; \"\"; false\n- person tickets-plan: [ticket, plan]; \"\"; true\n- person tickets-approve: [ticket, approve]; \"<refs>\"; true\n- person tickets-run: [ticket, run]; \"\"; true\n- person board-show: [board]; \"\"; false\n- person board-create: [board, create]; \"\"; false\n- person board-publish: [board, publish]; \"\"; false\n- person board-branches: [board, branches]; \"\"; false\n- person board-prune: [board, prune]; \"\"; false\n- person board-release: [release]; \"[<version>]\"; true\n- person claim-take: [claim, take]; \"<tickets>\"; false\n- person claim-handover: [claim, handover]; \"<ticket> --to <person>\"; false\n- person claim-release: [claim, release]; \"<ticket>\"; false\n- person claim-idle: [claim, idle]; \"\"; false\n- terminal init: [init]; \"\"; false\n- terminal adopt: [adopt]; \"\"; false\n- terminal install: []; \"\"; false (the install of hscaffold itself)\n\nEvery entry has a one-sentence summary.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the command skills each adapter renders",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/skill/test_form.py",
      "tests/contract/ai/skill/test_lack.py",
      "tests/contract/ai/skill/test_template.py",
      "tests/contract/ai/skill/fake/command_tool.py",
      "tests/contract/ai/skill/fake/bare_tool.py"
    ],
    "brief": "Write the contract tests of the command skills that every AI coding tool adapter renders: REQ-T13-10, the form a tool offers when it has no skills, and the gap reported when it has neither skills nor custom commands (REQ-T05-07).\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Copy the shape of the neighbouring tests in `tests/contract/ai/` (`conftest.py`, `fake/`, `common/test_lack.py`).\n\n- `test_form.py`, one `TestForm` class, parametrised over the shipped adapters: Claude Code, Codex, Gemini, Cursor, Antigravity and the common layer of `extension/adapter/ai/common/md.py`.\n  - `command_form()` is `FileKind.SKILL`.\n  - `files(config, AiToolScope.PROJECT)` holds, for each person command, the specs of `command_files`, and every path is unique.\n  - Cursor gives two copies per command, `.cursor/skills/<name>/SKILL.md` and `.grok/skills/<name>/SKILL.md`. Claude Code gives `.claude/skills/<name>/SKILL.md`.\n  - `command_paths(command, scope)` equals the paths of `command_files(scope)` for that command.\n  - The skills that exist today (`board`, `interview`, `release`, `rule-add`, `hscaffold`, `ticket-plan`, `ticket-run`, where an adapter has them) are still listed, unchanged.\n- `test_lack.py`, one `TestLack` class:\n  - `fake/command_tool.py` is an adapter with `COMMANDS` and no `SKILLS`. Its `command_form()` is `FileKind.COMMAND` and its command files are of the command kind.\n  - `fake/bare_tool.py` is an adapter with neither. Its `command_form()` is `None`, `command_files` and `command_templates` are empty, and `lacks()` holds a `SKILLS` lack whose message names its display name.\n  - Each fake class subclasses `AiToolAdapter`, one class per file.\n- `test_template.py`, one `TestTemplate` class: for every shipped adapter, every template id of `command_files` is the id of one template in `templates()`, and its path is an existing file.\n\nThe tests must fail now.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "`uv run pytest tests/contract/ai/skill/test_form.py tests/contract/ai/skill/test_lack.py tests/contract/ai/skill/test_template.py -n 2` is collected and fails only on the missing command methods, catalogue and templates, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of a command skill run with a stand-in hscaffold",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/skill/run/test_run.py",
      "tests/contract/ai/skill/run/test_confirmation.py",
      "tests/contract/ai/skill/run/stand_in_hscaffold.py",
      "tests/contract/ai/skill/run/skill_line.py",
      "tests/contract/ai/skill/run/conftest.py",
      "tests/contract/ai/skill/run/line.py"
    ],
    "brief": "Write the tests that run each command skill against a stand-in `hscaffold` (TICKET.md AC2, AC3 and AC7), on Windows, macOS and Linux.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC2 and AC3), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md (REQ-T08-07), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08: a script becomes a one-line call to hscaffold).\n\n- `stand_in_hscaffold.py` holds one helper class, `StandInHscaffold`. It writes into a temporary folder an `hscaffold` executable that records its arguments and its working folder in a JSON file, prints a fixed output line, and exits with a code the test sets. On POSIX it is a script whose shebang is `sys.executable`, made executable. On Windows it is `hscaffold.cmd`, calling `sys.executable` on a script with `%*`.\n- `skill_line.py` holds one helper class, `SkillLine`. It takes the rendered text of a skill and finds its single fenced `shell` block holding one line that starts with `hscaffold`. It replaces the `<arguments>` placeholder with `shlex.split` of the given arguments and returns the argument list.\n- `conftest.py` holds the fixtures: the catalogue, a project folder, and a PATH with the stand-in first. Run the command with `subprocess.run`, through `shutil.which(\"hscaffold\", path=...)`, in the project folder.\n- `test_run.py`, one `TestRun` class. For every person command of the packaged catalogue, render its template `src/hscaffold/conf/templates/adapter/ai/command/<name>.md` through the existing `TemplateRenderer` and a sample `HarnessConfig` (reuse the fixtures of `tests/contract/ai/conftest.py`). Then check:\n  - The line runs `hscaffold <words>` followed by the given arguments, passed through unchanged. With the arguments `P2`, tickets-approve records `[\"ticket\", \"approve\", \"P2\"]`.\n  - The recorded working folder is the project folder.\n  - The output is what the stand-in printed.\n  - The exit code is the stand-in's (0, then 3).\n- `test_confirmation.py`, one `TestConfirmation` class:\n  - The skill of every command whose `confirms` is true holds the confirmation paragraph of the interface. The others do not.\n  - No shell line holds `--yes`.\n  - The rendered skill keeps the `name:` of its front matter equal to the command's name.\n\nThe tests must fail now, because the templates and the catalogue are missing.\n\nInterface (the tests and the code meet on it): Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/<name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:\n\n1. Front matter: a line \"---\", then \"name: <name>\", then \"description: <the command's summary, without its full stop> for {{ project.name }}.\", then \"---\".\n2. A blank line, then: \"Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:\"\n3. A fenced block opened by ```shell, holding the single line \"hscaffold <words joined by spaces> <arguments>\" (for example \"hscaffold ticket approve <arguments>\"), then the closing fence. The line never holds --yes.\n4. The line: \"Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.\"\n5. Only when the command's confirms is true, the paragraph: \"When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.\"\n\nThe catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str (\"hscaffold ticket approve\").\n\nThe person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].",
    "done_when": "`uv run pytest tests/contract/ai/skill/run -n 2` is collected and fails only on the missing catalogue and templates, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/<name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:\n\n1. Front matter: a line \"---\", then \"name: <name>\", then \"description: <the command's summary, without its full stop> for {{ project.name }}.\", then \"---\".\n2. A blank line, then: \"Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:\"\n3. A fenced block opened by ```shell, holding the single line \"hscaffold <words joined by spaces> <arguments>\" (for example \"hscaffold ticket approve <arguments>\"), then the closing fence. The line never holds --yes.\n4. The line: \"Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.\"\n5. Only when the command's confirms is true, the paragraph: \"When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.\"\n\nThe catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str (\"hscaffold ticket approve\").\n\nThe person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the check of the command skills",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/skill/test_check.py",
      "tests/engine/skill/conftest.py"
    ],
    "brief": "Write the tests of `CommandSkillCheck`, the check of the AI tool folder. It fails on a person's command that has no skill in a chosen tool, and names the command and the tool (TICKET.md AC4).\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC4), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07: a clean installation prints nothing), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07).\n\n`conftest.py` builds a sample `HarnessConfig` with Claude Code and Codex chosen at the project scope (reuse the existing config fixtures of `tests/contract/ai/` or `tests/engine/`). It also builds a project folder where, for each person command, every path of `adapter.command_paths(command, AiToolScope.PROJECT)` holds a file whose text contains `command.line()`.\n\n`test_check.py`, one `TestCommandSkillCheck` class, using the real `AdapterLookup`:\n- A clean folder gives `[]`.\n- A catalogue built with one more person command that has no file gives a problem naming that command's `line()` and the tool's display name, for each chosen tool.\n- A skill file removed by hand gives one problem naming the command and the tool.\n- A skill file that does not run its command gives a problem naming it.\n- The problems come sorted.\n\nThe test must fail now.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.skill.check:\n- class CommandSkillCheck\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.\n  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]\n    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).\n    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading \"~/\".\n    - A missing file gives f\"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}.\"\n    - A file whose text does not contain command.line() gives f\"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}.\"\n    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().\n    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.\n\nIt builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).",
    "done_when": "`uv run pytest tests/engine/skill -n 2` is collected and fails only because `hscaffold.engine.skill.check` does not exist yet, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.engine.skill.check:\n- class CommandSkillCheck\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.\n  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]\n    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).\n    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading \"~/\".\n    - A missing file gives f\"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}.\"\n    - A file whose text does not contain command.line() gives f\"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}.\"\n    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().\n    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.\n\nIt builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Test of the command skills in a generated harness",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/skill/test_generation.py"
    ],
    "brief": "Write the end-to-end test of TICKET.md AC1. In a sample project with every AI coding tool chosen, when the harness is generated, each person command of the catalogue has its skill in each tool's folder, and each is a managed file listed in the manifest.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC1), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09).\n\nCopy the way an existing test generates a project with the real pipeline, such as `tests/contract/ai/common/test_upgrade.py` or the tests of `module/setup/generation/`. Change no source file and no other test.\n\nOne `TestGeneration` class:\n- Choose Claude Code, Codex, Gemini, Cursor, Antigravity and the common layer at the project scope.\n- Generate.\n- For each tool and each person command of `HarnessCommandCatalogFile().read()`, every path of `adapter.command_paths(command, AiToolScope.PROJECT)` exists, holds `command.line()`, and is an entry of the manifest written by the generation.\n- If the pipeline cannot choose a tool in the sample, record why in the test's docstring and keep the others.\n\nThe test must fail now.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "`uv run pytest tests/contract/ai/skill/test_generation.py -n 2` is collected and fails only on the missing command skills, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "The harness command models",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/skill/__init__.py",
      "src/hscaffold/model/core/skill/command/__init__.py",
      "src/hscaffold/model/core/skill/command/command.py",
      "src/hscaffold/model/core/skill/command/enums.py",
      "src/hscaffold/model/core/skill/command/exception/__init__.py",
      "src/hscaffold/model/core/skill/command/exception/harness_command_exceptions.py",
      "src/hscaffold/model/core/skill/catalog/__init__.py",
      "src/hscaffold/model/core/skill/catalog/catalog.py",
      "src/hscaffold/model/core/skill/catalog/exception/__init__.py",
      "src/hscaffold/model/core/skill/catalog/exception/harness_command_catalog_exceptions.py"
    ],
    "brief": "Write the Pydantic models of the catalogue of harness commands, `HarnessCommand` and `HarnessCommandCatalog`, with their enum and their grouped exceptions. Follow the interface exactly. The tests of K01 are already written.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md \"Models (D37)\", \"Pydantic models\", \"Exceptions\" and \"Messages\".\n\nThe models import only `hscaffold.model` and `hscaffold.core.exception` and never log. Every field has `Field(description=...)` and a `validate_<field>` validator with `mode=\"before\"` that raises its own exception, with `Invalid <field>: {value!r}.` then `Must be ...`. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.model.core.skill.command.enums:\n- @unique class CommandKind(StrEnum): PERSON = \"person\" (a command a person runs, rendered as a skill); TERMINAL = \"terminal\" (a command that runs before any skill exists, never a skill).\n\nModule hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):\n- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file\n- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.\n\nModule hscaffold.model.core.skill.command.command:\n- class HarnessCommand(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - NAME_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n  - WORD_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9-]*$\"\n  - EXECUTABLE: ClassVar[str] = \"hscaffold\"\n  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.\n  - words: List[str] = []. The words after hscaffold, such as [\"ticket\", \"approve\"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.\n  - arguments: str = \"\". The usage of the arguments shown to the person, such as \"<refs>\". Stripped, may be empty. None becomes \"\". Raises SEHarnessCommandInvalidArguments when it is not a str.\n  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.\n  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.\n  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.\n  - @model_validator(mode=\"after\"): a PERSON command with no words raises SEHarnessCommandNoWords.\n  - def line(self) -> str: \"hscaffold\" followed by the words, joined by single spaces (\"hscaffold ticket approve\"), or \"hscaffold\" alone when there are no words.\n\nModule hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):\n- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file\n- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.\n\nModule hscaffold.model.core.skill.catalog.catalog:\n- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.\n  - @model_validator(mode=\"after\"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.\n  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.\n  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.\n  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.",
    "done_when": "`uv run pytest tests/model/core/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/skill` and `uv run ruff check src/hscaffold/model/core/skill` report nothing.",
    "interface": "Module hscaffold.model.core.skill.command.enums:\n- @unique class CommandKind(StrEnum): PERSON = \"person\" (a command a person runs, rendered as a skill); TERMINAL = \"terminal\" (a command that runs before any skill exists, never a skill).\n\nModule hscaffold.model.core.skill.command.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_exceptions.py):\n- SEInvalidHarnessCommandException(SEInvalidModelException), first in the file\n- SEHarnessCommandInvalidArguments, SEHarnessCommandInvalidConfirms, SEHarnessCommandInvalidKind, SEHarnessCommandInvalidName, SEHarnessCommandInvalidSummary, SEHarnessCommandInvalidWords, SEHarnessCommandNoWords: each subclasses SEInvalidHarnessCommandException.\n\nModule hscaffold.model.core.skill.command.command:\n- class HarnessCommand(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - NAME_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9]*(-[a-z0-9]+)*$\"\n  - WORD_PATTERN: ClassVar[str] = r\"^[a-z][a-z0-9-]*$\"\n  - EXECUTABLE: ClassVar[str] = \"hscaffold\"\n  - name: str. The skill name of a person command, or the command's own name for a terminal one. Stripped. Raises SEHarnessCommandInvalidName when it is not a str, is empty, or does not match NAME_PATTERN.\n  - words: List[str] = []. The words after hscaffold, such as [\"ticket\", \"approve\"]. None becomes []. Raises SEHarnessCommandInvalidWords when it is not a list of str each matching WORD_PATTERN.\n  - arguments: str = \"\". The usage of the arguments shown to the person, such as \"<refs>\". Stripped, may be empty. None becomes \"\". Raises SEHarnessCommandInvalidArguments when it is not a str.\n  - kind: CommandKind. Raises SEHarnessCommandInvalidKind when it is not a CommandKind or one of its values.\n  - confirms: bool = False. Whether the command asks the person a confirmation. None becomes False. Raises SEHarnessCommandInvalidConfirms when it is not a bool.\n  - summary: str. One sentence, stripped, non-empty. Raises SEHarnessCommandInvalidSummary otherwise.\n  - @model_validator(mode=\"after\"): a PERSON command with no words raises SEHarnessCommandNoWords.\n  - def line(self) -> str: \"hscaffold\" followed by the words, joined by single spaces (\"hscaffold ticket approve\"), or \"hscaffold\" alone when there are no words.\n\nModule hscaffold.model.core.skill.catalog.exception (its __init__ re-exports, in a sorted __all__, the classes of harness_command_catalog_exceptions.py):\n- SEInvalidHarnessCommandCatalogException(SEInvalidModelException), first in the file\n- SEHarnessCommandCatalogDuplicateName, SEHarnessCommandCatalogInvalidCommands: each subclasses SEInvalidHarnessCommandCatalogException.\n\nModule hscaffold.model.core.skill.catalog.catalog:\n- class HarnessCommandCatalog(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True)\n  - commands: List[HarnessCommand] = []. Each entry is a HarnessCommand or a mapping validated into one, and an invalid entry raises its own HarnessCommand exception. None becomes []. Raises SEHarnessCommandCatalogInvalidCommands when it is not a list.\n  - @model_validator(mode=\"after\"): two commands with the same name raise SEHarnessCommandCatalogDuplicateName.\n  - def person_commands(self) -> List[HarnessCommand]: the PERSON commands, in catalogue order.\n  - def terminal_commands(self) -> List[HarnessCommand]: the TERMINAL commands, in catalogue order.\n  - def find(self, name: str) -> Optional[HarnessCommand]: the command with that name, or None.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "The skill template of each harness command",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/ai/command/tickets-open.md",
      "src/hscaffold/conf/templates/adapter/ai/command/tickets-plan.md",
      "src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md",
      "src/hscaffold/conf/templates/adapter/ai/command/tickets-run.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-show.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-create.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-publish.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-branches.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-prune.md",
      "src/hscaffold/conf/templates/adapter/ai/command/board-release.md",
      "src/hscaffold/conf/templates/adapter/ai/command/claim-take.md",
      "src/hscaffold/conf/templates/adapter/ai/command/claim-handover.md",
      "src/hscaffold/conf/templates/adapter/ai/command/claim-release.md",
      "src/hscaffold/conf/templates/adapter/ai/command/claim-idle.md"
    ],
    "brief": "Write the skill template of every person command of the catalogue, one Markdown file per command, in exactly the format of the interface. Each skill passes its arguments through, runs `hscaffold <words>` in the project's folder, shows the output, and lets the exit code decide whether it reports a failure. The four commands that confirm ask in the chat.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md (REQ-T13-08: a script becomes a one-line call to hscaffold), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md (REQ-T08-07), docs/specs/03-technical/repository-layout.md (templates in conf/templates/<owner>/).\n\n- Each description reuses the summary of the command in the catalogue, written by K08.\n- Write plain British English with no em dash.\n- Use no template variable but `{{ project.name }}`.\n- The `<arguments>` placeholder and the fenced `shell` block are what the tests of K04 read.\n\nThe catalogue is read by the tests from `conf/app.yaml`, which belongs to K08. If its section is missing when you run the tests, report it in blocked_by and do not write it. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/<name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:\n\n1. Front matter: a line \"---\", then \"name: <name>\", then \"description: <the command's summary, without its full stop> for {{ project.name }}.\", then \"---\".\n2. A blank line, then: \"Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:\"\n3. A fenced block opened by ```shell, holding the single line \"hscaffold <words joined by spaces> <arguments>\" (for example \"hscaffold ticket approve <arguments>\"), then the closing fence. The line never holds --yes.\n4. The line: \"Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.\"\n5. Only when the command's confirms is true, the paragraph: \"When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.\"\n\nThe catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str (\"hscaffold ticket approve\").\n\nThe person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].",
    "done_when": "Every file listed exists in the format of the interface, `uv run pytest tests/contract/ai/skill/run -n 2` passes once the catalogue of K08 is in, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Skill templates (data, no Python module): one Markdown file per person command of the catalogue, src/hscaffold/conf/templates/adapter/ai/command/<name>.md, rendered by the existing TemplateRenderer with the harness configuration. Each file holds, in this order:\n\n1. Front matter: a line \"---\", then \"name: <name>\", then \"description: <the command's summary, without its full stop> for {{ project.name }}.\", then \"---\".\n2. A blank line, then: \"Run this command in the project's folder, with the arguments the person gave in place of `<arguments>`, passed through as they are, and nothing else:\"\n3. A fenced block opened by ```shell, holding the single line \"hscaffold <words joined by spaces> <arguments>\" (for example \"hscaffold ticket approve <arguments>\"), then the closing fence. The line never holds --yes.\n4. The line: \"Show its output in the chat as it is. Report a failure when the exit code is not 0, and a success otherwise.\"\n5. Only when the command's confirms is true, the paragraph: \"When the command asks for a confirmation, ask the person in the chat and wait for their answer. Do nothing more without it, and never answer for them.\"\n\nThe catalogue the tests and templates build on: hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read() -> HarnessCommandCatalog, from the harness-commands section of conf/app.yaml. HarnessCommandCatalog.person_commands() -> List[HarnessCommand]. HarnessCommand has name: str, words: List[str], arguments: str, kind: CommandKind, confirms: bool and summary: str, and line() -> str (\"hscaffold ticket approve\").\n\nThe person commands, by name with their words (confirms marked *): tickets-open [ticket, open]; tickets-plan* [ticket, plan]; tickets-approve* [ticket, approve]; tickets-run* [ticket, run]; board-show [board]; board-create [board, create]; board-publish [board, publish]; board-branches [board, branches]; board-prune [board, prune]; board-release* [release]; claim-take [claim, take]; claim-handover [claim, handover]; claim-release [claim, release]; claim-idle [claim, idle].",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "The catalogue of harness commands and its reader",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml",
      "src/hscaffold/core/skill/__init__.py",
      "src/hscaffold/core/skill/catalog/__init__.py",
      "src/hscaffold/core/skill/catalog/catalog.py",
      "src/hscaffold/core/skill/exception/__init__.py",
      "src/hscaffold/core/skill/exception/skill_errors.py"
    ],
    "brief": "Add the `harness-commands` section to `src/hscaffold/conf/app.yaml`: one catalogue, the commands of the interface in that order, with kebab-case keys (D38). Then write `HarnessCommandCatalogFile`, which reads and validates that section, and the `SESkillError` family. The tests of K02 are already written.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40: init, adopt and the install stay terminal commands), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md \"Data names (D38)\", \"Exceptions\", \"Loggers\" and \"Logging\".\n\nRead the section through `AppConfigFile.section` in `core/config/app/file.py`. Each summary is one plain British English sentence that says what the command does, taken from its Typer help text in `src/hscaffold/command/`. Leave every other section of `app.yaml` unchanged. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):\n- class SESkillError(SEError): the base of the errors met while reading the harness commands.\n- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.\n\nModule hscaffold.core.skill.catalog.catalog:\n- class HarnessCommandCatalogFile\n  - SECTION: ClassVar[str] = \"harness-commands\"\n  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.\n  - def read(self) -> HarnessCommandCatalog. Reads app.section(\"harness-commands\"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=<that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.\n\nModels it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = \"\", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = \"person\", TERMINAL = \"terminal\").\n\nThe content of the harness-commands section, in this order (name: words; arguments; confirms):\n- person tickets-open: [ticket, open]; \"\"; false\n- person tickets-plan: [ticket, plan]; \"\"; true\n- person tickets-approve: [ticket, approve]; \"<refs>\"; true\n- person tickets-run: [ticket, run]; \"\"; true\n- person board-show: [board]; \"\"; false\n- person board-create: [board, create]; \"\"; false\n- person board-publish: [board, publish]; \"\"; false\n- person board-branches: [board, branches]; \"\"; false\n- person board-prune: [board, prune]; \"\"; false\n- person board-release: [release]; \"[<version>]\"; true\n- person claim-take: [claim, take]; \"<tickets>\"; false\n- person claim-handover: [claim, handover]; \"<ticket> --to <person>\"; false\n- person claim-release: [claim, release]; \"<ticket>\"; false\n- person claim-idle: [claim, idle]; \"\"; false\n- terminal init: [init]; \"\"; false\n- terminal adopt: [adopt]; \"\"; false\n- terminal install: []; \"\"; false (the install of hscaffold itself)\n\nEvery entry has a one-sentence summary.",
    "done_when": "`uv run pytest tests/core/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/core/skill` and `uv run ruff check src/hscaffold/core/skill` report nothing.",
    "interface": "Module hscaffold.core.skill.exception (its __init__ re-exports, in a sorted __all__, the classes of skill_errors.py):\n- class SESkillError(SEError): the base of the errors met while reading the harness commands.\n- class SESkillCatalogInvalid(SESkillError): raised when the harness-commands section is missing, is not a list, or holds an invalid command.\n\nModule hscaffold.core.skill.catalog.catalog:\n- class HarnessCommandCatalogFile\n  - SECTION: ClassVar[str] = \"harness-commands\"\n  - def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None. app defaults to AppConfigFile(), the packaged conf/app.yaml.\n  - def read(self) -> HarnessCommandCatalog. Reads app.section(\"harness-commands\"), a list of mappings with the keys name, words, arguments, kind, confirms and summary, and validates it as HarnessCommandCatalog(commands=<that list>). Raises SESkillCatalogInvalid, with the original exception as its cause, when the section is missing or unreadable, is not a list, or a command or the catalogue is invalid. Logs at ERROR before it raises.\n\nModels it builds on: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand]; person_commands(), terminal_commands(), find(name) -> Optional[HarnessCommand]) and hscaffold.model.core.skill.command.command.HarnessCommand (name: str, words: List[str], arguments: str = \"\", kind: CommandKind, confirms: bool = False, summary: str; line() -> str), with hscaffold.model.core.skill.command.enums.CommandKind (PERSON = \"person\", TERMINAL = \"terminal\").\n\nThe content of the harness-commands section, in this order (name: words; arguments; confirms):\n- person tickets-open: [ticket, open]; \"\"; false\n- person tickets-plan: [ticket, plan]; \"\"; true\n- person tickets-approve: [ticket, approve]; \"<refs>\"; true\n- person tickets-run: [ticket, run]; \"\"; true\n- person board-show: [board]; \"\"; false\n- person board-create: [board, create]; \"\"; false\n- person board-publish: [board, publish]; \"\"; false\n- person board-branches: [board, branches]; \"\"; false\n- person board-prune: [board, prune]; \"\"; false\n- person board-release: [release]; \"[<version>]\"; true\n- person claim-take: [claim, take]; \"<tickets>\"; false\n- person claim-handover: [claim, handover]; \"<ticket> --to <person>\"; false\n- person claim-release: [claim, release]; \"<ticket>\"; false\n- person claim-idle: [claim, idle]; \"\"; false\n- terminal init: [init]; \"\"; false\n- terminal adopt: [adopt]; \"\"; false\n- terminal install: []; \"\"; false (the install of hscaffold itself)\n\nEvery entry has a one-sentence summary.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Command skills in the base AI tool adapter",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/tool.py",
      "tests/extension/adapter/ai/tool/catalog_ai_tool.py",
      "docs/technical/interfaces/ai-tool.md",
      "tests/contract/ai/common/test_md.py",
      "tests/contract/ai/common/test_upgrade.py",
      "tests/contract/ai/headless/test_unavailable.py",
      "tests/extension/adapter/ai/antigravity/surface/test_surfaces.py",
      "tests/extension/adapter/ai/antigravity/templates/test_generation.py",
      "tests/extension/adapter/ai/antigravity/test_files.py",
      "tests/extension/adapter/ai/claude/claude/test_files.py",
      "tests/extension/adapter/ai/codex/test_files.py",
      "tests/extension/adapter/ai/cursor/surface/test_surfaces.py",
      "tests/extension/adapter/ai/cursor/templates/test_catalog.py",
      "tests/extension/adapter/ai/cursor/templates/test_generation.py",
      "tests/extension/adapter/ai/cursor/test_files.py",
      "tests/extension/adapter/ai/cursor/test_headless.py",
      "tests/extension/adapter/ai/gemini/surface/test_surfaces.py",
      "tests/extension/adapter/ai/gemini/templates/test_generation.py",
      "tests/extension/adapter/ai/gemini/test_files.py"
    ],
    "brief": "Extend `AiToolAdapter` in `src/hscaffold/extension/adapter/ai/tool.py`, following the interface:\n- It reads the catalogue of harness commands once.\n- It picks the form the tool offers: a skill, otherwise a custom command, otherwise none.\n- It gives the templates, file specs and paths of the command skills.\n- `files()` appends them, and `lacks()` reports the gap of a tool with neither form.\n- It has a default public `templates()` that returns the command templates, so that Gemini and Antigravity, which do not override it, get them unchanged.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07), docs/specs/03-technical/repository-layout.md (repository layout), and AGENT.md \"Class layout\", \"Logging\" and \"Typing\".\n\nThe adapter still writes no file. Reading the packaged catalogue is like `catalog()` reading the provider catalogue. Keep every existing file spec and template as it is.\n\nThe tests of K03 for Claude Code, Codex, the common layer and Cursor pass only once K11 to K14 are done. Here, make the Gemini, Antigravity and fake-adapter cases pass. If an existing test elsewhere counts an adapter's exact files and now fails, report it in blocked_by with its path rather than changing it. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "The Gemini, Antigravity and fake-adapter cases of `uv run pytest tests/contract/ai/skill/test_form.py tests/contract/ai/skill/test_lack.py tests/contract/ai/skill/test_template.py -n 2` pass, `uv run pytest tests/contract/ai -n 2` shows no new failure besides the adapter cases left to K11 to K14, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src/hscaffold/extension/adapter/ai/tool.py` reports nothing.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "Command skills in the Claude Code adapter",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py"
    ],
    "brief": "Make `ClaudeCodeAdapter.templates()` return its own templates, sorted by id as today, followed by `command_templates()`, so that each harness command's skill renders at `.claude/skills/<name>/SKILL.md`. Change nothing else. The existing skills `board`, `interview`, `release` and `rule-add` stay as they are.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09). Update the class docstring. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "The Claude Code cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/claude -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/claude` reports nothing.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "Command skills in the Codex adapter",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/codex/codex.py"
    ],
    "brief": "Make the Codex adapter's `templates()` return the templates of its `_entries()`, as today, followed by `command_templates()`, so that each harness command's skill renders at `.agents/skills/<name>/SKILL.md`. Change nothing else. Its existing skills and its lack of custom commands stay as they are.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC1 names Codex), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09). Update the class docstring. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "The Codex cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/codex -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/codex` reports nothing.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Command skills in the common layer adapter",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/common/md.py"
    ],
    "brief": "Make the common layer adapter's `templates()` in `src/hscaffold/extension/adapter/ai/common/md.py` return its own templates, as today, followed by `command_templates()`, so that any tool with no adapter gets each harness command's skill at `.agents/skills/<name>/SKILL.md`. Change nothing else. Its existing skills stay as they are.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Update the class docstring. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "The common layer cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/contract/ai/common -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/common` reports nothing.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 5
  },
  {
    "id": "K14",
    "title": "Command skills for Cursor and Grok Build",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/cursor/cursor.py"
    ],
    "brief": "The one `cursor` adapter serves Cursor and Grok Build (TICKET.md assumption, Q14 open). Give it two copies of each harness command's skill:\n- Override `_command_names(command)` to return `cursor-<name>` and `grok-<name>`.\n- Teach `_target_path` to place a skill named `cursor-<name>` at `.cursor/skills/<name>/SKILL.md` and one named `grok-<name>` at `.grok/skills/<name>/SKILL.md`, when `PATHS` does not list the name. `PATHS` keeps priority.\n\nThe adapter keeps the base `templates()`. Its existing `TEMPLATES` and `PATHS` stay as they are.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09: `.cursor/skills/` and `.grok/skills/`), docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md (Q14). Update the class docstring. Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "done_when": "The Cursor cases of `uv run pytest tests/contract/ai/skill -n 2` pass, `uv run pytest tests/extension/adapter/ai/cursor -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/extension/adapter/ai/cursor` reports nothing.",
    "interface": "Module hscaffold.extension.adapter.ai.tool, class AiToolAdapter (existing), gains:\n- COMMAND_TEMPLATE_OWNER: ClassVar[Tuple[str, ...]] = (\"adapter\", \"ai\", \"command\")\n- COMMAND_LACK: ClassVar[Tuple[str, str]] = (\"The person runs the harness commands in a terminal, as hscaffold <command>.\", \"{name} has no skills and no custom commands, so the harness commands cannot be run from its chat.\")\n- attribute command_catalog: Optional[HarnessCommandCatalog], set to None in __init__ and read once by commands().\n- def _command_names(self, command: HarnessCommand) -> List[str]: the file names of the copies of one command's skill, [command.name] by default.\n- def commands(self) -> HarnessCommandCatalog: the catalogue of harness commands, read once through HarnessCommandCatalogFile().read(). Raises SESkillCatalogInvalid.\n- def command_form(self) -> Optional[FileKind]: FileKind.SKILL when AdapterCapability.SKILLS is in CAPABILITIES and FileKind.SKILL is in PROJECT_KINDS; otherwise FileKind.COMMAND when AdapterCapability.COMMANDS is in CAPABILITIES and FileKind.COMMAND is in PROJECT_KINDS; otherwise None.\n- def command_templates(self) -> List[Template]: for each person command of commands() and each name of _command_names(command), Template(id=f\"{self.ID}-command-{copy}\", version=self.TEMPLATE_VERSION, path=AppConfigFile().templates(*self.COMMAND_TEMPLATE_OWNER) / f\"{command.name}.md\"). [] when command_form() is None.\n- def command_files(self, scope: AiToolScope) -> List[FileSpec]: for each person command and copy, FileSpec(kind=<the form>, path=self.target_path(<the form>, copy, scope), template=f\"{self.ID}-command-{copy}\", template_version=self.TEMPLATE_VERSION, repository_only=False), only when the form is among the kinds of that scope. [] when command_form() is None. Raises SEAdapterScopeUnsupported for a scope the adapter does not declare.\n- def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: the target paths of the copies of any HarnessCommand, whether or not the adapter's catalogue lists it. [] when command_form() is None or the form is not a kind of that scope.\n- def templates(self) -> List[Template]: by default, command_templates(). An adapter that overrides it returns its own templates followed by command_templates(), each id once.\n- files(config, scope) returns the existing files followed by command_files(scope).\n- lacks() appends Lack(capability=AdapterCapability.SKILLS, replacement=COMMAND_LACK[0], message=COMMAND_LACK[1].format(name=self.DISPLAY_NAME)) when command_form() is None and SKILLS is not already a row of LACKS.\n\nOverrides:\n- ClaudeCodeAdapter.templates() (extension/adapter/ai/claude/claude.py), the Codex adapter's templates() (extension/adapter/ai/codex/codex.py) and the common layer adapter's templates() (extension/adapter/ai/common/md.py) return their own templates followed by command_templates().\n- The Cursor adapter (extension/adapter/ai/cursor/cursor.py): _command_names(command) returns [f\"cursor-{command.name}\", f\"grok-{command.name}\"]. _target_path writes FileKind.SKILL \"cursor-<name>\" at \".cursor/skills/<name>/SKILL.md\" and \"grok-<name>\" at \".grok/skills/<name>/SKILL.md\" when PATHS does not list the name, and PATHS still wins.\n- The Gemini and Antigravity adapters keep the base templates() and change nothing.\n\nCatalogue models used: hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands, person_commands(), terminal_commands(), find(name)), hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str), hscaffold.model.core.skill.command.enums.CommandKind (PERSON, TERMINAL), and hscaffold.core.skill.catalog.catalog.HarnessCommandCatalogFile().read(). The skill template of each person command is the file src/hscaffold/conf/templates/adapter/ai/command/<name>.md.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "The check of the command skills of the AI tool folder",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/engine/skill/__init__.py",
      "src/hscaffold/engine/skill/check.py"
    ],
    "brief": "Write `CommandSkillCheck` in the new engine feature folder `src/hscaffold/engine/skill/`. For each chosen AI coding tool and scope, it lists every person's command of the catalogue whose skill file is missing or does not run its command. Each problem names the command and the tool. A clean folder gives nothing.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10, AC4), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07), and AGENT.md \"Layers (D54)\", \"Loggers\" and \"Logging\".\n\nThe engine layer imports only extension, core and model. Open files with `encoding=\"utf-8\"`. Do not wire the check into `hscaffold doctor`: `module/lifecycle/` and its README are held by T7.05 (see the plan's assumptions). Do not touch the tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.skill.check:\n- class CommandSkillCheck\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.\n  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]\n    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).\n    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading \"~/\".\n    - A missing file gives f\"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}.\"\n    - A file whose text does not contain command.line() gives f\"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}.\"\n    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().\n    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.\n\nIt builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).",
    "done_when": "`uv run pytest tests/engine/skill -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/skill` and `uv run ruff check src/hscaffold/engine/skill` report nothing.",
    "interface": "Module hscaffold.engine.skill.check:\n- class CommandSkillCheck\n  - def __init__(self, lookup: Optional[AdapterLookup] = None, catalog: Optional[HarnessCommandCatalog] = None, logger: Optional[Logger] = None) -> None. lookup defaults to AdapterLookup(). catalog defaults to HarnessCommandCatalogFile().read(), read when problems first runs.\n  - def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]\n    - Walks each scope of lookup.scopes(config, None), each adapter of lookup.ai_tools(config, scope, None), each person command of the catalog, and each path of adapter.command_paths(command, scope).\n    - The scope root is project_root at the project scope. At the global scope it is home_root joined with the adapter's GLOBAL_ROOT without its leading \"~/\".\n    - A missing file gives f\"{adapter.DISPLAY_NAME}: command {command.line()} has no skill {command.name} at {path}.\"\n    - A file whose text does not contain command.line() gives f\"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {command.line()}.\"\n    - An adapter whose command_form() is None adds no problem, because its gap is reported by lacks().\n    - Returns the problems sorted, [] for a clean folder. Logs each problem at WARNING and the count at INFO. Raises SESkillCatalogInvalid when the default catalogue cannot be read.\n\nIt builds on AiToolAdapter.command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str], AiToolAdapter.command_form(self) -> Optional[FileKind], AiToolAdapter.DISPLAY_NAME and GLOBAL_ROOT; on AdapterLookup.scopes(config, chosen) -> List[AiToolScope] and AdapterLookup.ai_tools(config, scope, chosen) -> List[AiToolAdapter]; and on hscaffold.model.core.skill.catalog.catalog.HarnessCommandCatalog (commands: List[HarnessCommand], person_commands()) and hscaffold.model.core.skill.command.command.HarnessCommand (name, words, arguments, kind, confirms, summary; line() -> str).",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "READMEs of the new skill packages and of conf",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08",
      "K09",
      "K15"
    ],
    "files": [
      "src/hscaffold/model/core/skill/README.md",
      "src/hscaffold/core/skill/README.md",
      "src/hscaffold/engine/skill/README.md",
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Write the README of each new package and update the README of `conf/`, in the shape of the `readme` skill (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram.\n\n- `model/core/skill/`: the models of the catalogue of harness commands, their fields, and the person and terminal kinds.\n- `core/skill/`: the `harness-commands` section of `conf/app.yaml`, its reader and its errors, and the list of commands with their skill names.\n- `engine/skill/`: `CommandSkillCheck`, what it reports and why a tool with no skills reports its gap through `lacks()` instead. Say that it is not yet called by `hscaffold doctor`.\n- `conf/README.md` (existing): add the new `harness-commands` catalogue section of `app.yaml` and the new templates owner `templates/adapter/ai/command/`, one skill template per person command. Keep every other section as it is, and update its Mermaid diagram if it lists the sections or the template owners.\n\nFor the new READMEs, write `> No code graph: <why>` in place of the graph, since graphs are drawn when the phase ends (TKT-29). Do not touch any `.graphify/` folder or the container READMEs of `model/`, `core/` and `engine/`.\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md (D40), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md (REQ-T13-07), docs/specs/03-technical/repository-layout.md (repository layout: YAML and templates in conf/). Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/skill`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/skill`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/skill` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "READMEs of the AI tool adapters",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/README.md",
      "src/hscaffold/extension/adapter/ai/claude/README.md",
      "src/hscaffold/extension/adapter/ai/codex/README.md",
      "src/hscaffold/extension/adapter/ai/common/README.md",
      "src/hscaffold/extension/adapter/ai/cursor/README.md"
    ],
    "brief": "Update the README of the AI tool adapters and of each adapter changed by this ticket, keeping the shape of the `readme` skill.\n\n- `extension/adapter/ai/README.md`: the new command methods of `AiToolAdapter`, the form a tool offers (a skill, a custom command or a reported gap), and the shared templates of `conf/templates/adapter/ai/command/`. Update the Mermaid diagram if it shows the files an adapter lists.\n- Claude Code, Codex, the common layer and Cursor: the command skills in their file tables, their paths, and for Cursor the two copies in `.cursor/skills/` and `.grok/skills/`.\n\nKeep every other section as it is. Do not touch any `.graphify/` folder (TKT-29).\n\nApply: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md (REQ-T13-10), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md (REQ-T13-09), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md (REQ-T05-07). Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder <folder>` prints nothing for each of `src/hscaffold/extension/adapter/ai`, `src/hscaffold/extension/adapter/ai/claude`, `src/hscaffold/extension/adapter/ai/codex`, `src/hscaffold/extension/adapter/ai/common` and `src/hscaffold/extension/adapter/ai/cursor`.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
