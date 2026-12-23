# 🎫 T2.05: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written to the folder before a summary is confirmed (BR-F1-01), and a folder that holds a project is refused first (BR-F1-04), from [TICKET.md](TICKET.md).
- The engine names no pack or adapter: the steps list what the registry holds (maintainability budget in [TICKET.md](TICKET.md)).
- A result is a word, never colour alone (accessibility budget in [TICKET.md](TICKET.md)).
- `commands/` holds no logic, no `@classmethod` in `src/`, and enum values and keys are kebab-case ([`AGENT.md`](../../../AGENT.md)).
- One class and one file per entity, at most five files per folder, `match`/`case` on enums, ERROR log before each `raise` ([`AGENT.md`](../../../AGENT.md)).
- No mocks in tests ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | A step base class with a shared answer flow | `WizardStep.answer` owns the header, the interview skip and the done line, and each step writes only `_ask`, `_shown` and `_check` | Each step handles the interview skip itself | Classes that share a public method name share a base class (AGENT.md) |
| [📜 D2](#d2) | On No to 'Keep it?', how the key is asked again | Remove the key from `from_interview` and call `_ask` with the reduced answers | Call `_ask` unchanged and strip the key afterwards | `_ask` sees the final state of `from_interview` |
| [📜 D3](#d3) | How the interview file is read | A new `read_data` composing `_read` and `_parse`, logging only the path at DEBUG | Refactor `load` to call `read_data` | `load` stays untouched, so no regression risk |
| [📜 D4](#d4) | Dispatch of an interview key to its model | `match`/`case` in `_value`, and `WizardAnswers().model_copy(update=...)` | A table of key to model class | AGENT.md asks for `match`/`case` on branching and keeps typing precise |
| [📜 D5](#d5) | Where each refusal is logged | `_refuse` only builds the exception, and each raise site logs ERROR just before it | Log inside `_refuse` | The `raise-log` convention scanner needs the log next to the raise. |
| [📜 D6](#d6) | The list validators of `WizardAnswers` | One `mode=before` validator per list field that builds the items and checks distinct ids | A before validator for `None` plus an after validator for duplicates | One validator per field and one exception path |
| [📜 D7](#d7) | Model validator without `@classmethod` | `validate_entry` of `LanguageChoice` is a `mode=before` model validator written with `cls` and no `@classmethod` | An explicit `@classmethod` | `@classmethod` is forbidden in `src/` (D37) and the neighbouring field validators do the same. |
| [📜 D8](#d8) | How a language is stored with its toolchain | `ChoicePrompt` on the declared toolchain names | Always store the toolchain name | D39 and the ticket say `{id, toolchain}` only when it is not the default |
| [📜 D9](#d9) | Caching the installed packs in the language step | A public attribute `installed`, filled at the first `packs()` call | Reload from the registry at each call | One load and one warning per run. |
| [📜 D10](#d10) | Warning about a missing tool | Both on the console (`LineKind.WARNING`) and on the logger | Console only | The person sees it and the log keeps it (AGENT.md logging). |
| [📜 D11](#d11) | Requirements between modules | A fixpoint loop over `REQUIRES` | A single pass in `REQUIRES` order | Handles chains and cascading switch-offs whatever the order of the pairs |
| [📜 D12](#d12) | Validation of each field in the project, Git and management steps | Build the model per field and catch the `SEInvalid<Model>Config` exceptions, re-asking only that field | Re-ask all fields on any error | Reuses the P0 rules in one place |
| [📜 D13](#d13) | The main branch against the development branch | The main-branch loop accepts `SEGitConfigSameBranches` as valid | A placeholder development branch | Field validators run before the model validator, so a same-branches error proves the main branch is valid. |
| [📜 D14](#d14) | The token check rule | A known prefix, or a single word of at least 32 letters, digits, `_` and `-` holding both letters and digits | An entropy estimate | Simple and deterministic (BR-F1-06: no credential in `harness.yaml`). |
| [📜 D15](#d15) | Machine check details | Git found with `shutil.which` on the environment's PATH, a git that fails reads as FAIL 'not found' | `subprocess` alone with `env=` | The check never raises, as the interface requires |
| [📜 D16](#d16) | Welcome screen result lines | A private helper with `match`/`case` on `CheckStatus` | A status-to-kind dict | The word shows in plain and rich modes, as accessibility asks (never colour alone). |
| [📜 D17](#d17) | Splitting `init` in the wizard | `init` holds the `try`/`except KeyboardInterrupt` | One long body | The catch covers the no-terminal check too |
| [📜 D18](#d18) | Command class shape | `InitCommand` follows `DoctorCommand`: own logger, version reader, no logger to `super().__init__` | Pass the logger to the base | AGENT.md forbids handing the logger to the base |
| [📜 D19](#d19) | The AI tools step | Scopes and numbering come from the real adapters | Hard-code which tool is dual-scope | The engine names no adapter (maintainability budget) |
| [📜 D20](#d20) | Tests with real things, no mocks | Real `TerminalConsole` over `TtyProbe`, real fake executables and a real PATH, a real `Registry` over a throw-away site, a pseudo-terminal `Popen` with a timeout for `init` | Mocks of prompts or `check_available` | AGENT.md: prefer real things, `unittest.mock` is not used |
| [📜 D21](#d21) | README of the setup folder | The interview section stays below the wizard flow | Rewrite for the wizard only | The folder still holds the interview code |
| [📜 D22](#d22) | Documenting `CANCELLED` and `read_data` | `CANCELLED` is documented as an exit code, not an exception | An `SEException` for the interrupt | It is an `IntEnum` member, so the README says so. |

## <a id="d1"></a>📜 D1: A step base class with a shared answer flow

**Chosen:** `WizardStep.answer` owns the header, the interview skip and the done line, and each step writes only `_ask`, `_shown` and `_check` · **Where:** [`src/hscaffold/modules/setup/steps/step.py:100`](../../../src/hscaffold/modules/setup/steps/step.py#L100) · **Source:** plan, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Classes that share a public method name share a base class (AGENT.md); BR-F11-07 is applied once, not six times. | The base class constrains the six steps to one shape. |
| Each step handles the interview skip itself | Not stated by the worker. | Each step could differ widely in its flow. |

**Trade-off:** The base class constrains the six steps to one shape.

**Revisit when:** A step needs a flow `answer` cannot express.

## <a id="d2"></a>📜 D2: On No to 'Keep it?', how the key is asked again

**Chosen:** Remove the key from `from_interview` and call `_ask` with the reduced answers · **Where:** [`src/hscaffold/modules/setup/steps/step.py:107`](../../../src/hscaffold/modules/setup/steps/step.py#L107) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | `_ask` sees the final state of `from_interview`; the original answers stay unchanged. | The answers are copied once more. |
| Call `_ask` unchanged and strip the key afterwards | Not stated by the worker. | Stripping afterwards would let `_ask` see a key it should ask. |

**Trade-off:** The answers are copied once more.

**Revisit when:** The interview gains keys that need other handling.

## <a id="d3"></a>📜 D3: How the interview file is read

**Chosen:** A new `read_data` composing `_read` and `_parse`, logging only the path at DEBUG · **Where:** [`src/hscaffold/config/harness_config_file.py:161`](../../../src/hscaffold/config/harness_config_file.py#L161) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | `load` stays untouched, so no regression risk; one class holds every operation on `harness.yaml` (AGENT.md). | `read_data` and `load` both repeat the `_parse(_read())` call. |
| Refactor `load` to call `read_data`; duplicate the read and parse logic | Not stated by the worker. | Refactoring `load` was not needed; duplicating would split the logic. |

**Trade-off:** `read_data` and `load` both repeat the `_parse(_read())` call.

**Revisit when:** A third reader of the file appears.

## <a id="d4"></a>📜 D4: Dispatch of an interview key to its model

**Chosen:** `match`/`case` in `_value`, and `WizardAnswers().model_copy(update=...)` · **Where:** [`src/hscaffold/modules/setup/interviews/interview_answers.py:83`](../../../src/hscaffold/modules/setup/interviews/interview_answers.py#L83) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | AGENT.md asks for `match`/`case` on branching and keeps typing precise; `model_copy` avoids mypy errors on `**kwargs`. | `model_copy` skips re-validation, but the values are already validated models. |
| A table of key to model class; `WizardAnswers(**update)` | Not stated by the worker. | A table would need a cast for the model type. |

**Trade-off:** `model_copy` skips re-validation, but the values are already validated models.

**Revisit when:** The interview gains many more keys.

## <a id="d5"></a>📜 D5: Where each refusal is logged

**Chosen:** `_refuse` only builds the exception, and each raise site logs ERROR just before it · **Where:** [`src/hscaffold/modules/setup/interviews/interview_answers.py:51`](../../../src/hscaffold/modules/setup/interviews/interview_answers.py#L51) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The `raise-log` convention scanner needs the log next to the raise. | A few repeated lines. |
| Log inside `_refuse` | Not stated by the worker. | The scanner would fail it. |

**Trade-off:** A few repeated lines.

**Revisit when:** The scanner changes.

## <a id="d6"></a>📜 D6: The list validators of `WizardAnswers`

**Chosen:** One `mode=before` validator per list field that builds the items and checks distinct ids · **Where:** [`src/hscaffold/models/setup/wizard_answers/wizard_answers.py:62`](../../../src/hscaffold/models/setup/wizard_answers/wizard_answers.py#L62) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | One validator per field and one exception path; models validate in the Pydantic style of AGENT.md. | Item errors surface from `LanguageChoice` or `AiToolConfig` as they are built. |
| A before validator for `None` plus an after validator for duplicates; a `model_validator(mode='after')` | Not stated by the worker. | Two validators split one rule. |

**Trade-off:** Item errors surface from `LanguageChoice` or `AiToolConfig` as they are built.

**Revisit when:** A field needs cross-field rules.

## <a id="d7"></a>📜 D7: Model validator without `@classmethod`

**Chosen:** `validate_entry` of `LanguageChoice` is a `mode=before` model validator written with `cls` and no `@classmethod` · **Where:** [`src/hscaffold/models/setup/language_choices/language_choice.py:35`](../../../src/hscaffold/models/setup/language_choices/language_choice.py#L35) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | `@classmethod` is forbidden in `src/` (D37) and the neighbouring field validators do the same. | Relies on Pydantic wrapping the validator as a classmethod. |
| An explicit `@classmethod` | Not stated by the worker. | Forbidden by AGENT.md. |

**Trade-off:** Relies on Pydantic wrapping the validator as a classmethod.

**Revisit when:** Pydantic stops wrapping it.

## <a id="d8"></a>📜 D8: How a language is stored with its toolchain

**Chosen:** `ChoicePrompt` on the declared toolchain names; the default toolchain is held as a bare id (toolchain `None`) · **Where:** [`src/hscaffold/modules/setup/toolchains/toolchain_question.py:81`](../../../src/hscaffold/modules/setup/toolchains/toolchain_question.py#L81) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | D39 and the ticket say `{id, toolchain}` only when it is not the default; the prompt refuses unknown names itself. | The default and an explicit default read the same. |
| Always store the toolchain name; a number-based menu | Not stated by the worker. | Always storing the name departs from D39. |

**Trade-off:** The default and an explicit default read the same.

**Revisit when:** D39 changes.

## <a id="d9"></a>📜 D9: Caching the installed packs in the language step

**Chosen:** A public attribute `installed`, filled at the first `packs()` call · **Where:** [`src/hscaffold/modules/setup/languages/language_step.py:211`](../../../src/hscaffold/modules/setup/languages/language_step.py#L211) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | One load and one warning per run. | `packs()` never sees packs installed later in the same step instance. |
| Reload from the registry at each call; a private attribute (forbidden by AGENT.md) | Not stated by the worker. | Reloading would warn several times. |

**Trade-off:** `packs()` never sees packs installed later in the same step instance.

**Revisit when:** A pack can be installed during a run.

## <a id="d10"></a>📜 D10: Warning about a missing tool

**Chosen:** Both on the console (`LineKind.WARNING`) and on the logger · **Where:** [`src/hscaffold/modules/setup/languages/language_step.py:100`](../../../src/hscaffold/modules/setup/languages/language_step.py#L100) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The person sees it and the log keeps it (AGENT.md logging). | Two outputs of one message. |
| Console only; logger only | Not stated by the worker. | Each alone loses one audience. |

**Trade-off:** Two outputs of one message.

**Revisit when:** The console becomes noisy.

## <a id="d11"></a>📜 D11: Requirements between modules

**Chosen:** A fixpoint loop over `REQUIRES`; the modules question is not asked when no module is built · **Where:** [`src/hscaffold/modules/setup/modules/module_step.py:70`](../../../src/hscaffold/modules/setup/modules/module_step.py#L70) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Handles chains and cascading switch-offs whatever the order of the pairs; avoids an empty prompt. | A loop; departs from the literal 'asks' of the interface. |
| A single pass in `REQUIRES` order; asking with zero choices | Not stated by the worker. | A single pass misses chains. |

**Trade-off:** A loop; departs from the literal 'asks' of the interface.

**Revisit when:** The requirement graph is large.

## <a id="d12"></a>📜 D12: Validation of each field in the project, Git and management steps

**Chosen:** Build the model per field and catch the `SEInvalid<Model>Config` exceptions, re-asking only that field · **Where:** [`src/hscaffold/modules/setup/git_hosts/git_host_step.py:99`](../../../src/hscaffold/modules/setup/git_hosts/git_host_step.py#L99) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Reuses the P0 rules in one place; `GitConfig` is built from its kebab-case keys because `HarnessSection` refuses snake_case (D38). | The model is built several times. |
| Re-ask all fields on any error; duplicate the model's rules in the step | Not stated by the worker. | Duplicating rules would drift. |

**Trade-off:** The model is built several times.

**Revisit when:** A model's rules need a field-level API.

## <a id="d13"></a>📜 D13: The main branch against the development branch

**Chosen:** The main-branch loop accepts `SEGitConfigSameBranches` as valid; the development loop catches the whole exception · **Where:** [`src/hscaffold/modules/setup/git_hosts/git_host_step.py:76`](../../../src/hscaffold/modules/setup/git_hosts/git_host_step.py#L76) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Field validators run before the model validator, so a same-branches error proves the main branch is valid. | A main branch typed as `develop` makes the development branch be asked again. |
| A placeholder development branch; asking both together | Not stated by the worker. | A placeholder is an invented value. |

**Trade-off:** A main branch typed as `develop` makes the development branch be asked again.

**Revisit when:** The rule moves to a field validator.

## <a id="d14"></a>📜 D14: The token check rule

**Chosen:** A known prefix, or a single word of at least 32 letters, digits, `_` and `-` holding both letters and digits · **Where:** [`src/hscaffold/modules/setup/tokens/token_check.py:46`](../../../src/hscaffold/modules/setup/tokens/token_check.py#L46) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Simple and deterministic (BR-F1-06: no credential in `harness.yaml`). | Can miss exotic tokens and flag a long mixed identifier. |
| An entropy estimate; a regex per provider | Not stated by the worker. | An entropy estimate is not deterministic by hand; regexes need a catalogue (a follow-up). |

**Trade-off:** Can miss exotic tokens and flag a long mixed identifier.

**Revisit when:** The catalogue follow-up is done.

## <a id="d15"></a>📜 D15: Machine check details

**Chosen:** Git found with `shutil.which` on the environment's PATH, a git that fails reads as FAIL 'not found'; the width reads `probe.width()` then `COLUMNS`; `require` branches with `match`/`case` on the result name · **Where:** [`src/hscaffold/modules/setup/machines/machine_check.py:82`](../../../src/hscaffold/modules/setup/machines/machine_check.py#L82) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The check never raises, as the interface requires; the width shows when piped. | A broken git reads like a missing one; ties `require` to two name strings. |
| `subprocess` alone with `env=`; raising on a bad git; `os.get_terminal_size`; `if`/`elif` or a dict of exception classes | Not stated by the worker. | Raising breaks the interface. |

**Trade-off:** A broken git reads like a missing one; ties `require` to two name strings.

**Revisit when:** A third required check.

## <a id="d16"></a>📜 D16: Welcome screen result lines

**Chosen:** A private helper with `match`/`case` on `CheckStatus`; the text is '<word> <name>: <detail>' · **Where:** [`src/hscaffold/modules/setup/welcomes/welcome_screen.py:41`](../../../src/hscaffold/modules/setup/welcomes/welcome_screen.py#L41) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The word shows in plain and rich modes, as accessibility asks (never colour alone). | The word is part of the text. |
| A status-to-kind dict; the theme's badge word alone | Not stated by the worker. | Badge words depend on the theme. |

**Trade-off:** The word is part of the text.

**Revisit when:** The theme owns the words.

## <a id="d17"></a>📜 D17: Splitting `init` in the wizard

**Chosen:** `init` holds the `try`/`except KeyboardInterrupt`; `_welcome` and `_steps` are helpers; the check runs once before the screen and `require` after; `environment` defaults on `is not None` · **Where:** [`src/hscaffold/modules/setup/wizards/wizard.py:116`](../../../src/hscaffold/modules/setup/wizards/wizard.py#L116) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The catch covers the no-terminal check too; results are reused; an empty environment in the tests is kept. | A little more indirection. |
| One long body; calling `check()` inside `show()`; `environment or os.environ` | Not stated by the worker. | A long body breaks short methods. |

**Trade-off:** A little more indirection.

**Revisit when:** The wizard gains a step that must not be cancelled.

## <a id="d18"></a>📜 D18: Command class shape

**Chosen:** `InitCommand` follows `DoctorCommand`: own logger, version reader, no logger to `super().__init__`; the file is `init/init.py`; registered after the doctor command · **Where:** [`src/hscaffold/commands/init/init.py:32`](../../../src/hscaffold/commands/init/init.py#L32) · **Source:** K19, K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | AGENT.md forbids handing the logger to the base; `commands/` is at its five-file limit. | One more folder level; only the help order is affected. |
| Pass the logger to the base; put it in `commands/`; end of the list | Not stated by the worker. | The limit would be exceeded. |

**Trade-off:** One more folder level; only the help order is affected.

**Revisit when:** The folder limit changes.

## <a id="d19"></a>📜 D19: The AI tools step

**Chosen:** Scopes and numbering come from the real adapters; the adapter is built with `registry.get` and an `issubclass` check; the scope question lives in `_scope_of` with `match`/`case` · **Where:** [`src/hscaffold/modules/setup/ai_tools/ai_tool_step.py:91`](../../../src/hscaffold/modules/setup/ai_tools/ai_tool_step.py#L91) · **Source:** K17, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The engine names no adapter (maintainability budget); no `Any` or cast. | A small extra branch. |
| Hard-code which tool is dual-scope; a cast; inline branches | Not stated by the worker. | Hard-coding names an adapter. |

**Trade-off:** A small extra branch.

**Revisit when:** An adapter needs more than two scopes.

## <a id="d20"></a>📜 D20: Tests with real things, no mocks

**Chosen:** Real `TerminalConsole` over `TtyProbe`, real fake executables and a real PATH, a real `Registry` over a throw-away site, a pseudo-terminal `Popen` with a timeout for `init`; parametrised only where the exception is the same; the six model tests keep their pinned names · **Where:** [`tests/setup/commands/test_init.py:62`](../../../tests/setup/commands/test_init.py#L62) · **Source:** K01 to K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | AGENT.md: prefer real things, `unittest.mock` is not used; six pinned model test names. | Slower than stubs; some helper duplication across folders; a failure names a case less directly. |
| Mocks of prompts or `check_available`; `pty.fork`; one test per field | Not stated by the worker. | Mocks are forbidden here. |

**Trade-off:** Slower than stubs; some helper duplication across folders; a failure names a case less directly.

**Revisit when:** A shared setup conftest becomes allowed.

## <a id="d21"></a>📜 D21: README of the setup folder

**Chosen:** The interview section stays below the wizard flow; one flowchart numbering the nodes as the code prints; the unwritable-folder refusal named in the machine check bullet · **Where:** [`src/hscaffold/modules/setup/README.md:103`](../../../src/hscaffold/modules/setup/README.md#L103) · **Source:** K20, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The folder still holds the interview code; it follows `MachineCheck.require()`. | A longer README; the prose lists six steps while the screens number five. |
| Rewrite for the wizard only; a sequence diagram; describe it in the folder check | Not stated by the worker. | Dropping it leaves code undocumented. |

**Trade-off:** A longer README; the prose lists six steps while the screens number five.

**Revisit when:** The interview moves out of the folder.

## <a id="d22"></a>📜 D22: Documenting `CANCELLED` and `read_data`

**Chosen:** `CANCELLED` is documented as an exit code, not an exception; `read_data` as its own step in the config README; `init` as a new numbered step of the commands README · **Where:** [`src/hscaffold/exceptions/enums.py:18`](../../../src/hscaffold/exceptions/enums.py#L18) · **Source:** K22, K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | It is an `IntEnum` member, so the README says so. | Steps are renumbered. |
| An `SEException` for the interrupt; a second diagram; appending without renumbering | Not stated by the worker. | An exception class would not match the enum. |

**Trade-off:** Steps are renumbered.

**Revisit when:** The interrupt carries data.

## 🧐 Assumptions behind the choices

None.
