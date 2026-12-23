# 🎫 T0.08 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
- [📌 REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [📌 REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
- [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [🔌 I-T01-01: Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md)
- [⚙️ T9 Terminal experience](../../specs/03-technical/t09-terminal-experience/README.md)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T0.08 builds the logging set-up, the SE exception bases and errors that say what to do. Two packages hold the work:

- `src/hscaffold/exceptions/` holds `ExitCode` (an IntEnum with 0, 1 and 2) and the three roots `SEException`, `SEError` (exit 1) and `SEInvalidModelException` (exit 2). The roots live in `base_exceptions.py`, as AGENT.md requires.
- `src/hscaffold/terminal/` holds three classes:
  - `SecretMask` is a `logging.Filter` that masks registered secrets.
  - `LogSetup` puts one stderr handler on the `hscaffold` logger, at the level `HSCAFFOLD_LOG_LEVEL` names. The default is WARNING, and an unknown name gives a warning that does not quote the value.
  - `ErrorReport.guard` runs the Typer application. When an SE exception escapes, it writes the masked cause and action on stderr and returns the exit code.

`HscaffoldCommand.main` wires these three together without any logic of its own. The `HscaffoldCommand` file (`hscaffold_command.py`) is held by T0.05, so the ticket waits until T0.05 merges.

Wave 1 has six test-writer tasks:

- the exception bases and the enum;
- the catalogue test over every SE class (criterion 6);
- the mask;
- the log set-up;
- the error report;
- child-process tests of the installed `hscaffold`, which compare stdout at DEBUG and at ERROR and check the default level, an unknown level and exit code 2.

Five implementer tasks follow their tests. Three doc-writer tasks then cover the READMEs and graphs of `exceptions/`, `terminal/` and `commands/`. The container README `src/hscaffold/README.md` is left to `integrate`.

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the criteria cite technical requirements.
- HSCAFFOLD_LOG_LEVEL is a Proposed name; exit code 130 and --debug are Proposed and left out of the criteria.
- REQ-T09-06 criterion 5 (unexpected exception line) is not in the row's done-when, so it is left out.
- No colour code on stderr (REQ-T01-04 criterion 6) belongs to T0.09 and is left out.
- Registry error listing installed names belongs to T0.07; rich/plain rendering to T0.09.
- docs/technical/ holds only a README, so no design page is linked; the Security NFR page was chosen as the budget (NFR-SEC-02), which is my reading since the row names none.
- T0.05 holds src/hscaffold/commands/hscaffold_command.py, src/hscaffold/commands/README.md and src/hscaffold/terminal/README.md. It is committed on feature/tickets but not merged. K11, K13 and K14 must change these files: the console script points to HscaffoldCommand.main, so the logging set-up cannot reach the real command any other way. The start rule (TKT-16) therefore holds T0.08 until T0.05 merges.
- The layout tree of docs/specs/03-technical/repository-layout.md names no logging folder. SecretMask, LogSetup and ErrorReport go in the existing src/hscaffold/terminal/, which is T9 Terminal experience: it writes to stderr, and T0.09 will add its colour rules there. The exceptions go in src/hscaffold/exceptions/, which AGENT.md's Harness-Scaffold section names for the three roots.
- Hierarchy and exit codes: SEError and SEInvalidModelException subclass SEException. SEError and SEException exit 1 (a failed run or check), and SEInvalidModelException exits 2 (an invalid configuration or input). The codes are an @unique IntEnum ExitCode (SUCCESS 0, FAILURE 1, USAGE 2) in src/hscaffold/exceptions/enums.py. 130 for Ctrl+C is left out, because it is Proposed and kept out by TICKET.md.
- Every SE exception keeps the constructor (cause: str, action: str), and its message is the cause and the action on two lines. The catalogue test of criterion 6 builds each class with a sample cause and action to check them. Later tickets (T0.06, T0.07) must keep this constructor.
- The mask text is "***", because the specifications only say 'masks'. With no credential store yet (P4), criterion 7 is tested by registering a planted token with SecretMask and logging it at every level and in an error report.
- Level names are read after strip() and upper(), so 'debug' is DEBUG. The warning for an unknown name never quotes the value, because NFR-SEC-02 says no output holds a typed value.
- The stderr log format is '%(levelname)s %(name)s: %(message)s', in plain text. The specifications fix no format, and the colours and theme belong to T0.09.
- Only the 'hscaffold' logger is configured, never the root logger, so that libraries and pytest's caplog are left alone. Configuring it twice leaves one handler (REQ-T01-03).
- I-T01-01 says the command class turns an SE exception into its message and code. A command class may hold no try (AGENT.md), so HscaffoldCommand.main hands this to ErrorReport.guard, a module only the command path calls.
- Unexpected exceptions, which are not SE exceptions, keep Typer's default handling. The one-line 'failed unexpectedly' message and --debug (REQ-T09-06 criterion 5) are out of scope, as TICKET.md says.
- ErrorReport logs only the exception's type name, at INFO. With the default level, stderr therefore holds just the two lines of cause and action.
- src/hscaffold/README.md is listed among the container READMEs of the shared files, so no task owns it: `ticket_tree.py integrate` redraws it (TKT-29). tests/layout/test_repository_layout.py is not changed to list exceptions/, because it checks only the folders of the layout page.
- tests/commands/ gets one new file, test_log_levels.py, which brings the folder to five Python files, the limit. The other test files of tests/commands/ and tests/terminal/test_version_flag.py, held by T0.05, are not changed.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K08](#k08) | 2 of 2 |
| 3 | [K09](#k09), [K10](#k10), [K12](#k12) | 3 of 3 |
| 4 | [K11](#k11), [K13](#k13) | 2 of 2 |
| 5 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the SE exception bases and ExitCode | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Catalogue test over every exception class of the engine | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K03](#k03) Tests of SecretMask, the log filter that masks typed secrets | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K04](#k04) Tests of LogSetup, the stderr logging set-up at HSCAFFOLD_LOG_LEVEL | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of ErrorReport, which turns an SE exception into stderr lines and an exit code | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K06](#k06) Child-process tests of hscaffold at several log levels and on a usage error | 🧪 test-writer | none | [K11](#k11) |
| 2 | [K07](#k07) The hscaffold.exceptions package: ExitCode and the three SE roots | 🐍 implementer | [K01](#k01), [K02](#k02) | [K10](#k10), [K12](#k12), [K11](#k11) |
| 2 | [K08](#k08) SecretMask: the log filter that masks registered secrets | 🐍 implementer | [K03](#k03) | [K09](#k09), [K10](#k10), [K13](#k13) |
| 3 | [K09](#k09) LogSetup: one stderr handler at the level HSCAFFOLD_LOG_LEVEL names | 🐍 implementer | [K04](#k04), [K08](#k08) | [K11](#k11), [K13](#k13) |
| 3 | [K10](#k10) ErrorReport: SE exceptions become a cause, an action and an exit code | 🐍 implementer | [K05](#k05), [K07](#k07), [K08](#k08) | [K11](#k11), [K13](#k13) |
| 3 | [K12](#k12) README and graph of src/hscaffold/exceptions/ | 📝 doc-writer | [K07](#k07) | none |
| 4 | [K11](#k11) Wire the logging set-up and the error report into HscaffoldCommand.main | 🐍 implementer | [K06](#k06), [K07](#k07), [K09](#k09), [K10](#k10) | [K14](#k14) |
| 4 | [K13](#k13) Update the README and graph of src/hscaffold/terminal/ | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10) | none |
| 5 | [K14](#k14) Update the README and graph of src/hscaffold/commands/ | 📝 doc-writer | [K11](#k11) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the SE exception bases and ExitCode"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Catalogue test over every exception class of the engine"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of SecretMask, the log filter that masks typed secrets"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of LogSetup, the stderr logging set-up at HSCAFFOLD_LOG_LEVEL"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of ErrorReport, which turns an SE exception into stderr lines and an exit code"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Child-process tests of hscaffold at several log levels and on a usage error"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>The hscaffold.exceptions package: ExitCode and the three SE roots"]:::implementer
    K08["K08 · 🐍 implementer<br/>SecretMask: the log filter that masks registered secrets"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>LogSetup: one stderr handler at the level HSCAFFOLD_LOG_LEVEL names"]:::implementer
    K10["K10 · 🐍 implementer<br/>ErrorReport: SE exceptions become a cause, an action and an exit code"]:::implementer
    K12["K12 · 📝 doc-writer<br/>README and graph of src/hscaffold/exceptions/"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Wire the logging set-up and the error report into HscaffoldCommand.main"]:::implementer
    K13["K13 · 📝 doc-writer<br/>Update the README and graph of src/hscaffold/terminal/"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>Update the README and graph of src/hscaffold/commands/"]:::doc_writer
  end
  K01 --> K07
  K02 --> K07
  K03 --> K08
  K04 --> K09
  K08 --> K09
  K05 --> K10
  K07 --> K10
  K08 --> K10
  K07 --> K12
  K06 --> K11
  K07 --> K11
  K09 --> K11
  K10 --> K11
  K08 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the SE exception bases and ExitCode

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/exceptions/test_base_exceptions.py`
- `tests/exceptions/test_enums.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/exceptions/test_base_exceptions.py tests/exceptions/test_enums.py` fails only on the import of the not-yet-written module hscaffold.exceptions, and `uv run ruff check tests/exceptions` passes.

**Brief:**

Write the tests of the engine's three root exceptions and of the exit-code enum, before the code exists. The interface below fixes what you test.

Specifications:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 3: a cause and an action, one sentence per line ending with a full stop; exit code 1 for a failed run or check, 2 for a usage or configuration error.
- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE names and exception shape.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Exit codes': 0, 1 and 2.

What to write:
1. tests/exceptions/test_base_exceptions.py, with one class TestBaseExceptions:
   - SEException's EXIT_CODE is FAILURE, SEError's is FAILURE, SEInvalidModelException's is USAGE.
   - SEError and SEInvalidModelException subclass SEException.
   - cause and action are stored stripped.
   - message is the cause, a newline, then the action, with no trailing newline.
   - str(error) == error.message and error.args == (error.message,).
   - exit_code returns the class's EXIT_CODE, and a subclass defined in the test that sets EXIT_CODE = ExitCode.USAGE reports USAGE.
   - Each class can be raised and caught as SEException (pytest.raises with the exact class).
   - Import the classes from the package: from hscaffold.exceptions import SEError, SEException, SEInvalidModelException.
2. tests/exceptions/test_enums.py, with one class TestEnums:
   - ExitCode has exactly SUCCESS = 0, FAILURE = 1 and USAGE = 2.
   - It is an IntEnum, its values are unique, and int(ExitCode.USAGE) == 2.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class per file, and no __init__.py.
- Name tests as sentences.
- Use pytest.mark.parametrize for cases of the same behaviour.
- No mocks.
- Start each file with from __future__ import annotations. Typing comes from the typing module (List, Optional), never with |.

TKT-4: the files must load. The only expected collection error is the import of hscaffold.exceptions, which does not exist yet; report it.

Interface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):
- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = ["SEError", "SEException", "SEInvalidModelException"].
- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.

hscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):
- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:
  - SUCCESS = 0: the command did what it was asked.
  - FAILURE = 1: the work failed or a check found a problem.
  - USAGE = 2: the input is invalid (a configuration, an option, a folder).

hscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:
- class SEException(Exception): the root of every exception of the engine.
  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.
  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.
  - action (str): one sentence that says what to do next, ending with a full stop.
  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.
  - @property def message(self) -> str: returns f"{self.cause}\n{self.action}": one sentence per line, no trailing newline.
- class SEError(SEException): the base of every error family SE&lt;Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEInvalidModelException(SEException): the base of every SEInvalid&lt;Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Contract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:
- its name starts with SE;
- it subclasses SEException;
- it keeps the constructor (cause: str, action: str);
- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.

### <a id="k02"></a>K02: Catalogue test over every exception class of the engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/exceptions/test_exception_catalog.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/exceptions/test_exception_catalog.py` fails only on the import of the not-yet-written module hscaffold.exceptions, and `uv run ruff check tests/exceptions/test_exception_catalog.py` passes.

**Brief:**

Write the catalogue test of acceptance criterion 6 of docs/tickets/T0.08/TICKET.md. It lists every exception class the engine defines and checks that 100 % of them start with SE and carry a cause, an action and an exit code.

Specifications:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), 'Measure' and 'Tests': a catalogue test lists every error class and checks each has a cause, an action and an exit code.
- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE names.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), exit codes 1 and 2.

What to write: tests/exceptions/test_exception_catalog.py, with one class TestExceptionCatalog.
- Find the classes: import every module of the hscaffold package with pkgutil.walk_packages(hscaffold.__path__, "hscaffold.") and importlib.import_module. Collect, through inspect, every class that subclasses BaseException and whose __module__ starts with "hscaffold". Put this in a private method of the test class, because nothing may sit at module level.
- The catalogue holds at least SEException, SEError and SEInvalidModelException.
- Each class's name starts with "SE".
- Each class subclasses SEException.
- Each class's EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE.
- Each class, built with a sample cause and action (for example "Cannot read harness.yaml." and "Fix the file, then run hscaffold again."):
  - has a message whose lines are exactly the cause and then the action, each ending with a full stop;
  - has an exit_code equal to its EXIT_CODE;
  - gives str(error) == error.message.
- When one class fails, the test names it in the assertion message.

The test must keep passing when later tickets add exception classes, with no change to it.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class, no __init__.py, test names as sentences.
- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.
- No mocks.

TKT-4: the file must load. The only expected collection error is the import of hscaffold.exceptions, which does not exist yet; report it.

Interface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):
- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = ["SEError", "SEException", "SEInvalidModelException"].
- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.

hscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):
- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:
  - SUCCESS = 0: the command did what it was asked.
  - FAILURE = 1: the work failed or a check found a problem.
  - USAGE = 2: the input is invalid (a configuration, an option, a folder).

hscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:
- class SEException(Exception): the root of every exception of the engine.
  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.
  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.
  - action (str): one sentence that says what to do next, ending with a full stop.
  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.
  - @property def message(self) -> str: returns f"{self.cause}\n{self.action}": one sentence per line, no trailing newline.
- class SEError(SEException): the base of every error family SE&lt;Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEInvalidModelException(SEException): the base of every SEInvalid&lt;Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Contract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:
- its name starts with SE;
- it subclasses SEException;
- it keeps the constructor (cause: str, action: str);
- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.

### <a id="k03"></a>K03: Tests of SecretMask, the log filter that masks typed secrets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/terminal/test_secret_mask.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/terminal/test_secret_mask.py` fails only on the import of the not-yet-written module hscaffold.terminal.secret_mask, and `uv run ruff check tests/terminal/test_secret_mask.py` passes.

**Brief:**

Write the tests of SecretMask, the logging.Filter that masks every secret registered with it, before the code exists. The interface below fixes what you test.

Specifications:
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2: the store registers each value it reads with a filter that masks it in every log handler.
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 4.
- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure): no output holds a secret.

What to write: tests/terminal/test_secret_mask.py, with one class TestSecretMask.
- mask() with nothing registered returns the text unchanged.
- A registered secret is replaced by MASK ("***") everywhere in the text, every occurrence.
- Two secrets where one contains the other: the longer one is masked whole, and no fragment of it is left.
- An empty or whitespace-only secret is ignored: mask() of any text is unchanged.
- Registering the same value twice keeps one entry in .secrets.
- filter() on a real logging.LogRecord whose msg is "token %s" with args (secret,):
  - returns True;
  - leaves record.getMessage() holding MASK and never the secret;
  - leaves record.args empty.
- filter() on a record with exc_info from a caught exception whose text holds the secret: the record's exc_text holds the traceback, masked.
- End to end: attach the mask to a logging.StreamHandler writing to an io.StringIO, on a logger of your own (a unique name). Log the secret at DEBUG, INFO, WARNING and ERROR, and with logger.exception. The captured text holds MASK and never the secret.
- register() logs at DEBUG but never the value: with caplog at DEBUG, no record holds the secret.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class, no __init__.py, test names as sentences.
- Use parametrize for the levels.
- No mocks: real LogRecords and real handlers. Remove the handlers you add.
- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.

TKT-4: the file must load. The only expected collection error is the import of hscaffold.terminal.secret_mask; report it.

Interface (the tests and the code meet on it): hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):
- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).
  - MASK: ClassVar[str] = "***"
  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).
  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.
  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.
  - def filter(self, record: LogRecord) -> bool:
    - sets record.msg = self.mask(record.getMessage()) and record.args = ();
    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);
    - then masks record.exc_text and record.stack_info when they are set;
    - always returns True;
    - never logs: it runs for every event, so its docstring carries the Notes bullet "- Runs for every event: ...".

### <a id="k04"></a>K04: Tests of LogSetup, the stderr logging set-up at HSCAFFOLD_LOG_LEVEL

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/terminal/test_log_setup.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/terminal/test_log_setup.py` fails only on the imports of the not-yet-written modules hscaffold.terminal.log_setup and hscaffold.terminal.secret_mask, and `uv run ruff check tests/terminal/test_log_setup.py` passes.

**Brief:**

Write the tests of LogSetup, before the code exists. LogSetup puts one stderr handler on the 'hscaffold' logger, at the level the environment variable HSCAFFOLD_LOG_LEVEL names, with WARNING as the default.

Specifications:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1 to 4.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams'.
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.
- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).

What to write: tests/terminal/test_log_setup.py, with one class TestLogSetup. Pass a plain dict as the environment, never os.environ.
- level():
  - {} gives logging.WARNING, and {"HSCAFFOLD_LOG_LEVEL": ""} gives WARNING too;
  - each of DEBUG, INFO, WARNING, ERROR and CRITICAL gives its level (parametrize);
  - "debug" and " Debug " give DEBUG;
  - "LOUD" gives WARNING.
- is_known(): True for unset, empty and the five names; False for "LOUD".
- configure():
  - returns a logging.StreamHandler named "hscaffold-stderr", whose stream is the sys.stderr of the time of the call (use capsys or capfd), whose formatter's format is FORMAT, and which carries the mask as a filter;
  - sets logging.getLogger("hscaffold").level to level();
  - when called twice, leaves exactly one handler named "hscaffold-stderr" on that logger.
- With capsys at the level ERROR, a DEBUG line from logging.getLogger("hscaffold.anything") does not reach stderr, an ERROR line does, and stdout stays empty. At DEBUG, the DEBUG line reaches stderr as "DEBUG hscaffold.anything: &lt;message>".
- With an unknown value ("LOUD"), configure() writes exactly one WARNING line to stderr. The line names HSCAFFOLD_LOG_LEVEL and never holds "LOUD". The level stays WARNING.
- A secret registered on the mask passed to LogSetup, then logged at DEBUG through a logger under "hscaffold", never appears on stderr, but "***" does.

Isolation: write a fixture that, after each test, removes and closes every handler named "hscaffold-stderr" from logging.getLogger("hscaffold") and restores its level. Configuring the 'hscaffold' logger otherwise leaks into other tests.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class, no __init__.py, test names as sentences.
- Use parametrize, and no mocks.
- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.

TKT-4: the file must load. The only expected collection errors are the imports of hscaffold.terminal.log_setup and hscaffold.terminal.secret_mask; report them.

Interface (the tests and the code meet on it): hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):
- class LogSetup: the logging set-up of the engine: one stderr handler on the "hscaffold" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).
  - VARIABLE: ClassVar[str] = "HSCAFFOLD_LOG_LEVEL"
  - LOGGER_NAME: ClassVar[str] = "hscaffold"
  - HANDLER_NAME: ClassVar[str] = "hscaffold-stderr"
  - FORMAT: ClassVar[str] = "%(levelname)s %(name)s: %(message)s"
  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING
  - LEVELS: ClassVar[Dict[str, int]] = {"CRITICAL": logging.CRITICAL, "DEBUG": logging.DEBUG, "ERROR": logging.ERROR, "INFO": logging.INFO, "WARNING": logging.WARNING}
  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.
  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.
  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that "debug" and " DEBUG " are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.
  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):
    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;
    - sets the logger's level to self.level();
    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;
    - leaves propagate unchanged and writes nothing to stdout;
    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;
    - returns the handler it added.

Uses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:
- MASK: ClassVar[str] = "***";
- __init__(self, logger: Optional[Logger] = None);
- register(self, secret: str) -> None;
- mask(self, text: str) -> str;
- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.

### <a id="k05"></a>K05: Tests of ErrorReport, which turns an SE exception into stderr lines and an exit code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/terminal/test_error_report.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/terminal/test_error_report.py` fails only on the imports of the not-yet-written modules hscaffold.terminal.error_report, hscaffold.terminal.secret_mask and hscaffold.exceptions, and `uv run ruff check tests/terminal/test_error_report.py` passes.

**Brief:**

Write the tests of ErrorReport, before the code exists. ErrorReport writes the cause and the action of an SE exception on stderr, one sentence per line with secrets masked, and returns its exit code. Its guard() runs a command callable and reports an SE exception that escapes it.

Specifications:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 4 and 6.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Errors' and 'Exit codes'.
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 3.
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 5.

What to write: tests/terminal/test_error_report.py, with one class TestErrorReport. Use capsys.
- write(SEError("Cannot write .claude/settings.json: permission denied.", "Fix the permission, then run hscaffold init again.")):
  - stderr is exactly the cause, a newline, the action and a newline;
  - stdout is empty;
  - it returns ExitCode.FAILURE.
- write(SEInvalidModelException(...)) returns ExitCode.USAGE.
- A secret registered on the mask and planted in the cause is printed as "***" and never as itself.
- guard() with a callable that records its keyword arguments and returns: returns ExitCode.SUCCESS, and the callable got prog_name equal to the name given.
- guard() with a callable that raises SEInvalidModelException: returns ExitCode.USAGE, and stderr holds the two lines.
- guard() with a callable that raises SEError: returns ExitCode.FAILURE.
- guard() with a callable that raises SystemExit(0): the SystemExit propagates (pytest.raises(SystemExit)).
- guard() with a callable that raises ValueError: the ValueError propagates.
- With caplog at DEBUG, write() logs the exception's type name and never its cause or action text.

Write the stand-in callables as methods of the test class or as small classes in their own helper file, since nothing may sit at module level. If you need a helper file, put it in the test class instead: this task owns only test_error_report.py.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class, no __init__.py, test names as sentences.
- Use parametrize, and no mocks.
- Assert the specific exception type.
- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.

TKT-4: the file must load. The only expected collection errors are the imports of hscaffold.terminal.error_report, hscaffold.terminal.secret_mask and hscaffold.exceptions; report them.

Interface (the tests and the code meet on it): hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):
- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).
  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.
  - def write(self, error: SEException) -> ExitCode:
    - writes self.mask.mask(error.cause) + "\n" + self.mask.mask(error.action) + "\n" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;
    - logs at INFO the exception's type name and its exit code only, never its text;
    - returns error.exit_code.
  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:
    - calls application(prog_name=name);
    - returns ExitCode.SUCCESS when it returns;
    - when it raises an SEException (any subclass), returns self.write(error);
    - lets every other exception, SystemExit included, propagate unchanged.
    - Imports no Typer, since Typer is imported only in commands/.

Uses:
- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):
  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f"{cause}\n{action}"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.
  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.
- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.
- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = "***", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.

### <a id="k06"></a>K06: Child-process tests of hscaffold at several log levels and on a usage error

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/commands/test_log_levels.py`

**Done when:** `uv run --all-packages pytest --collect-only -q tests/commands/test_log_levels.py` collects with no error, and `uv run ruff check tests/commands/test_log_levels.py` passes; the tests fail on the current code because hscaffold does not read HSCAFFOLD_LOG_LEVEL yet.

**Brief:**

Write the end-to-end tests of acceptance criteria 1, 2, 3 and 5 of docs/tickets/T0.08/TICKET.md. They run the installed console script hscaffold as a child process, the way tests/commands/test_second_run.py does: read it, but do not change it, because T0.05 holds it.

Specifications:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1, 2, 3 and 5, and 'Tests': tests/commands/ runs each command at two levels and compares stdout.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams', 'Exit codes' and 'Tests'.
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criterion 3.

What to write: tests/commands/test_log_levels.py, with one class TestLogLevels.
- Find the script with shutil.which("hscaffold", path=sysconfig.get_path("scripts")) and run it with subprocess.run in tmp_path, with capture_output and a timeout.
- Build the environment from a copy of os.environ with HSCAFFOLD_LOG_LEVEL removed, plus NO_COLOR=1, COLUMNS=120 and TERM=dumb. Then set HSCAFFOLD_LOG_LEVEL per case.
- Criterion 1: for --version and --help (parametrize), stdout at DEBUG and stdout at ERROR are byte-for-byte equal and the exit codes are 0. stderr at DEBUG holds at least one line that starts with "DEBUG hscaffold", and stderr at ERROR is empty.
- Criterion 2: with the variable unset, --version writes nothing to stderr and exits 0.
- INFO: --version at INFO writes at least one line that starts with "INFO " and no line that starts with "DEBUG ".
- Lower case: "debug" behaves as DEBUG.
- Criterion 3: with HSCAFFOLD_LOG_LEVEL=LOUD, --version exits 0, and its stdout equals the stdout of the run with the variable unset. stderr holds exactly one line, which starts with "WARNING ", holds "HSCAFFOLD_LOG_LEVEL" and does not hold "LOUD".
- Criterion 5: hscaffold --no-such-option exits 2, and stdout is empty at DEBUG and at ERROR.

The file imports no new hscaffold module, so it collects now. Its tests fail until K11 wires the logging set-up into HscaffoldCommand.main.

Keep tests/commands/ at five Python files: this is the only new file there.

Rules (AGENT.md 'Tests'):
- One Test&lt;Subject> class, no __init__.py, test names as sentences.
- Use parametrize, and no mocks.
- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.

Interface (the tests and the code meet on it): hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = "hscaffold", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.
- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).
- The console script stays hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main".

Modules it uses:
- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = "***".
- hscaffold.terminal.log_setup.LogSetup:
  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);
  - configure(self) -> logging.Handler;
  - VARIABLE = "HSCAFFOLD_LOG_LEVEL", LOGGER_NAME = "hscaffold", FORMAT = "%(levelname)s %(name)s: %(message)s" and DEFAULT_LEVEL = logging.WARNING.
- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.
- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.

Observable behaviour of the installed console script hscaffold:
- The stdout of --version ("hscaffold &lt;version>\n") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.
- stderr lines read "&lt;LEVEL> &lt;logger name>: &lt;message>".
- With the variable unset, --version writes nothing to stderr and exits 0.
- At DEBUG, stderr holds DEBUG lines of loggers under "hscaffold". At ERROR, stderr is empty for --version.
- A level name is read case-insensitively.
- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.
- An unknown option exits 2 with nothing on stdout.

### <a id="k07"></a>K07: The hscaffold.exceptions package: ExitCode and the three SE roots

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K02](#k02) | [K10](#k10), [K12](#k12), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/exceptions/__init__.py`
- `src/hscaffold/exceptions/base_exceptions.py`
- `src/hscaffold/exceptions/enums.py`

**Done when:** `uv run pytest tests/exceptions -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/exceptions tests/exceptions` and `uv run ruff format --check src/hscaffold/exceptions` pass, and `uv run mypy src/hscaffold/exceptions` reports no error.

**Brief:**

Create the package src/hscaffold/exceptions/ exactly as the interface below says, so that the tests of K01 (tests/exceptions/test_base_exceptions.py, tests/exceptions/test_enums.py) and K02 (tests/exceptions/test_exception_catalog.py) pass.

Specifications:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md): a cause and an action, one sentence per line, and an exit code.
- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE exceptions as the coding rules shape them.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): exit codes 0, 1 and 2.
- The repository layout (docs/specs/03-technical/repository-layout.md).

AGENT.md rules that apply:
- The three roots live only in src/hscaffold/exceptions/base_exceptions.py (the Harness-Scaffold section, 'Exceptions').
- exceptions/__init__.py re-exports every exception through a sorted __all__, with no group comments.
- ExitCode goes in enums.py with @unique, and its members are listed under Attributes:.
- Each class and method has a Google docstring, with every attribute (the ClassVars included) under Attributes:.
- Exceptions are data holders: they never log.
- Typing comes from the typing module (ClassVar), never with |, and nothing sits at module level but imports, classes and __all__.
- from __future__ import annotations comes first, with the import group comments in the non-init files.
- Write in British English, with no em dash.

The clean fixture tests/conventions/fixtures/clean/src/hscaffold/exceptions/ shows the expected shape. Read it, but do not change it.

Interface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):
- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = ["SEError", "SEException", "SEInvalidModelException"].
- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.

hscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):
- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:
  - SUCCESS = 0: the command did what it was asked.
  - FAILURE = 1: the work failed or a check found a problem.
  - USAGE = 2: the input is invalid (a configuration, an option, a folder).

hscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:
- class SEException(Exception): the root of every exception of the engine.
  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE
  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.
  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.
  - action (str): one sentence that says what to do next, ending with a full stop.
  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.
  - @property def message(self) -> str: returns f"{self.cause}\n{self.action}": one sentence per line, no trailing newline.
- class SEError(SEException): the base of every error family SE&lt;Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
- class SEInvalidModelException(SEException): the base of every SEInvalid&lt;Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.

Contract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:
- its name starts with SE;
- it subclasses SEException;
- it keeps the constructor (cause: str, action: str);
- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.

### <a id="k08"></a>K08: SecretMask: the log filter that masks registered secrets

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09), [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/secret_mask.py`

**Done when:** `uv run pytest tests/terminal/test_secret_mask.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/secret_mask.py` and `uv run ruff format --check src/hscaffold/terminal/secret_mask.py` pass, and `uv run mypy src/hscaffold/terminal/secret_mask.py` reports no error.

**Brief:**

Write src/hscaffold/terminal/secret_mask.py exactly as the interface below says, so that tests/terminal/test_secret_mask.py (written by K03) passes.

Specifications:
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 4.
- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).

AGENT.md rules that apply:
- One class per file, with the logger as the last constructor argument, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.
- The banners 'Internal Helpers Methods' then 'Publicly Exposed Methods'.
- A Google docstring on the class and every method, with every attribute under Attributes:, and Args:, Returns: and Raises: where they apply.
- Lazy log arguments, and never a secret in a log.
- **filter() and mask() must never log**: a filter that logs feeds its own handler. Mark them as running for every event with the Notes: bullet "- Runs for every event: ..." so that the silent-function rule exempts them.
- Typing comes from the typing module (Set, ClassVar, Optional), never with |, Any or object.
- The import group comments, British English and no em dash.

mypy: logging.Filter.filter in typeshed returns Union[bool, LogRecord]. Returning bool is a valid narrowing, and needs no ignore.

The folder src/hscaffold/terminal/ holds version_flag.py (T0.05). After K08, K09 and K10 it holds four Python files, under the limit of five.

Interface (the tests and the code meet on it): hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):
- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).
  - MASK: ClassVar[str] = "***"
  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).
  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.
  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.
  - def filter(self, record: LogRecord) -> bool:
    - sets record.msg = self.mask(record.getMessage()) and record.args = ();
    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);
    - then masks record.exc_text and record.stack_info when they are set;
    - always returns True;
    - never logs: it runs for every event, so its docstring carries the Notes bullet "- Runs for every event: ...".

### <a id="k09"></a>K09: LogSetup: one stderr handler at the level HSCAFFOLD_LOG_LEVEL names

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08) | [K11](#k11), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/log_setup.py`

**Done when:** `uv run pytest tests/terminal/test_log_setup.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/log_setup.py` and `uv run ruff format --check src/hscaffold/terminal/log_setup.py` pass, and `uv run mypy src/hscaffold/terminal/log_setup.py` reports no error.

**Brief:**

Write src/hscaffold/terminal/log_setup.py exactly as the interface below says, so that tests/terminal/test_log_setup.py (written by K04) passes. It builds on SecretMask (K08).

Specifications:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1 to 4: logs on stderr, WARNING by default, an unknown name warns and keeps WARNING, no secret in a log line.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams'.
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.
- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure): the warning on an unknown level never quotes the value typed.

AGENT.md rules that apply:
- One class per file, with the logger last in the constructor, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.
- Constants as ClassVar in UPPER_CASE above the constructor.
- The banners, with the sync methods before any async one.
- A Google docstring on everything, with Args:, Returns: and Attributes:.
- Lazy log arguments. A message of two sentences follows the 'Messages' shape: one sentence per source line, and the first line ends with `# noqa: E501`.
- Every function of several statements logs at the levels that apply (DEBUG for the level chosen).
- Use match/case where you branch on a value, Mapping, Dict and Optional from typing, and never |, Any or object.
- Write nothing to stdout, and never print.

Configure only the "hscaffold" logger, never the root logger, so that pytest's caplog keeps working.

Interface (the tests and the code meet on it): hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):
- class LogSetup: the logging set-up of the engine: one stderr handler on the "hscaffold" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).
  - VARIABLE: ClassVar[str] = "HSCAFFOLD_LOG_LEVEL"
  - LOGGER_NAME: ClassVar[str] = "hscaffold"
  - HANDLER_NAME: ClassVar[str] = "hscaffold-stderr"
  - FORMAT: ClassVar[str] = "%(levelname)s %(name)s: %(message)s"
  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING
  - LEVELS: ClassVar[Dict[str, int]] = {"CRITICAL": logging.CRITICAL, "DEBUG": logging.DEBUG, "ERROR": logging.ERROR, "INFO": logging.INFO, "WARNING": logging.WARNING}
  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.
  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.
  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that "debug" and " DEBUG " are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.
  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):
    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;
    - sets the logger's level to self.level();
    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;
    - leaves propagate unchanged and writes nothing to stdout;
    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;
    - returns the handler it added.

Uses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:
- MASK: ClassVar[str] = "***";
- __init__(self, logger: Optional[Logger] = None);
- register(self, secret: str) -> None;
- mask(self, text: str) -> str;
- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.

### <a id="k10"></a>K10: ErrorReport: SE exceptions become a cause, an action and an exit code

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K07](#k07), [K08](#k08) | [K11](#k11), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/error_report.py`

**Done when:** `uv run pytest tests/terminal/test_error_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/error_report.py` and `uv run ruff format --check src/hscaffold/terminal/error_report.py` pass, and `uv run mypy src/hscaffold/terminal/error_report.py` reports no error.

**Brief:**

Write src/hscaffold/terminal/error_report.py exactly as the interface below says, so that tests/terminal/test_error_report.py (written by K05) passes. It builds on hscaffold.exceptions (K07) and SecretMask (K08).

Specifications:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 4 and 6: a cause and an action, one sentence per line on stderr, exit code 1 or 2, and a quoted value that is never a secret.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Errors': an SE exception is turned into the message and the code on the command path only, never by a pack or an adapter.
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 3.
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 5.

Rules that apply:
- **No Typer import here**: Typer is imported only in src/hscaffold/commands/ (the command-line-library rule). guard() takes any callable.
- **No method named run, start or stop**: the runnable-lifecycle rule would ask for a Runnable base.
- AGENT.md: catch the specific type (except SEException as error).
- Log the type name only, never the exception's text, because it could quote a typed value (AGENT.md 'Logging', NFR-SEC-02).
- One class per file, with the logger last in the constructor, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.
- The banners, Google docstrings with Args: and Returns:, typing from the typing module (Callable, Optional), never |, Any or object, and the import group comments.
- Never print: write to sys.stderr.
- Unexpected exceptions, which are not SE exceptions, are left to propagate. Their one-line message and --debug are out of scope (TICKET.md, 'Assumptions').

Interface (the tests and the code meet on it): hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):
- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).
  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.
  - def write(self, error: SEException) -> ExitCode:
    - writes self.mask.mask(error.cause) + "\n" + self.mask.mask(error.action) + "\n" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;
    - logs at INFO the exception's type name and its exit code only, never its text;
    - returns error.exit_code.
  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:
    - calls application(prog_name=name);
    - returns ExitCode.SUCCESS when it returns;
    - when it raises an SEException (any subclass), returns self.write(error);
    - lets every other exception, SystemExit included, propagate unchanged.
    - Imports no Typer, since Typer is imported only in commands/.

Uses:
- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):
  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f"{cause}\n{action}"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.
  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.
  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.
- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.
- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = "***", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.

### <a id="k12"></a>K12: README and graph of src/hscaffold/exceptions/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/exceptions/README.md`
- `src/hscaffold/exceptions/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/exceptions` prints nothing.

**Brief:**

Write the README of the new package src/hscaffold/exceptions/ in the shape of the root README, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/exceptions`.

Use src/hscaffold/terminal/README.md as the model of the sections: header, status note, table of contents, overview with a 'Delivers | Specification' table, business logic, how it works with a Mermaid diagram, code graph, structure, usage, testing, related documentation.

The README explains:
- the three roots: SEException, then SEError for a failed run or check (exit 1), then SEInvalidModelException for an invalid configuration or input (exit 2);
- ExitCode (0, 1, 2);
- the message shape: a cause that names the file, key, tool or value, then an action, one sentence per line;
- how a new family is added in exceptions/&lt;domain>_errors.py or exceptions/&lt;model>_exceptions.py and re-exported by __init__.py;
- the catalogue test, tests/exceptions/test_exception_catalog.py, which checks every class.

Link these pages by ID:
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);
- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md);
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);
- the repository layout (docs/specs/03-technical/repository-layout.md).

Do not touch src/hscaffold/README.md: it is a container README that `ticket_tree.py integrate` redraws. Write in British English, with no em dash.

### <a id="k11"></a>K11: Wire the logging set-up and the error report into HscaffoldCommand.main

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K07](#k07), [K09](#k09), [K10](#k10) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/hscaffold_command.py`

**Done when:** `uv run pytest tests/commands -n 2`, `uv run pytest tests/terminal -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/commands` and `uv run ruff format --check src/hscaffold/commands/hscaffold_command.py` pass, and `uv run mypy src/hscaffold` reports no error.

**Brief:**

Change only HscaffoldCommand.main in src/hscaffold/commands/hscaffold_command.py, as the interface below says, so that the installed hscaffold logs to stderr at HSCAFFOLD_LOG_LEVEL and ends with the exit code of an SE exception. tests/commands/test_log_levels.py (K06) must then pass.

The tests T0.05 wrote must keep passing: tests/commands/test_console_script.py, test_hscaffold_command.py and test_second_run.py. For example, --version writes nothing to stderr when the variable is unset.

This file is held by T0.05, which is committed on feature/tickets and not merged yet. The start rule (TKT-16) holds the ticket until T0.05 is merged, so the file is free when this task runs.

Specifications:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1, 2, 3 and 5.
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams', 'Exit codes', 'Errors' and 'Implementations'.
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criterion 3.

Rules that apply:
- **A command class holds no logic**: no if, loop, try, with or comprehension, outside the logger default of __init__ (the command-logic rule in AGENT.md's Harness-Scaffold section).
- Nothing reads sys.argv: Typer's entry does. sys.exit is allowed.
- Keep the class layout, the banners and the docstrings. Update main's docstring with a Notes: section on the streams and the exit codes.
- Keep the import group comments.
- Do not change pyproject.toml: the console script stays the same.

Interface (the tests and the code meet on it): hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = "hscaffold", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.
- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).
- The console script stays hscaffold = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main".

Modules it uses:
- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = "***".
- hscaffold.terminal.log_setup.LogSetup:
  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);
  - configure(self) -> logging.Handler;
  - VARIABLE = "HSCAFFOLD_LOG_LEVEL", LOGGER_NAME = "hscaffold", FORMAT = "%(levelname)s %(name)s: %(message)s" and DEFAULT_LEVEL = logging.WARNING.
- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.
- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.

Observable behaviour of the installed console script hscaffold:
- The stdout of --version ("hscaffold &lt;version>\n") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.
- stderr lines read "&lt;LEVEL> &lt;logger name>: &lt;message>".
- With the variable unset, --version writes nothing to stderr and exits 0.
- At DEBUG, stderr holds DEBUG lines of loggers under "hscaffold". At ERROR, stderr is empty for --version.
- A level name is read case-insensitively.
- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.
- An unknown option exits 2 with nothing on stdout.

### <a id="k13"></a>K13: Update the README and graph of src/hscaffold/terminal/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K08](#k08), [K09](#k09), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/terminal/README.md`
- `src/hscaffold/terminal/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/terminal` prints nothing.

**Brief:**

Update src/hscaffold/terminal/README.md for the three new modules, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal`.

The new modules are:
- secret_mask.py: SecretMask, the log filter that masks registered secrets as "***";
- log_setup.py: LogSetup, one stderr handler on the 'hscaffold' logger at HSCAFFOLD_LOG_LEVEL, WARNING by default, with a warning and WARNING kept on an unknown name;
- error_report.py: ErrorReport, which writes the cause and action of an SE exception on stderr and returns its exit code, and whose guard() runs the Typer application.

Update these parts of the README:
- the status note (T0.08 adds them, and T0.09 brings the rich kit and the colour rules);
- the 'Delivers | Specification' table;
- the business logic (stdout is the same at every log level; no secret in a log or an error);
- the Mermaid diagram and its steps;
- the structure tree;
- the usage, for example `HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version`;
- the related documentation.

Link these pages by ID:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);
- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);
- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).

This README is held by T0.05 until T0.05 merges, and the start rule holds the ticket until then. Do not touch src/hscaffold/README.md, which is a container README. Write in British English, with no em dash.

### <a id="k14"></a>K14: Update the README and graph of src/hscaffold/commands/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

Update src/hscaffold/commands/README.md for the new HscaffoldCommand.main, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.

HscaffoldCommand.main now does three things:
- builds one SecretMask;
- configures logging with LogSetup (stderr, at HSCAFFOLD_LOG_LEVEL, WARNING by default);
- runs the Typer application through ErrorReport.guard and exits with its code: 0, 1 for a failed run or check, 2 for a usage or configuration error.

The command class still holds no logic.

Update the how-it-works steps and Mermaid diagram, the business logic (stdout is the same at every log level), the usage (`HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version`) and the related documentation.

Link these pages by ID:
- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);
- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);
- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

This README is held by T0.05 until T0.05 merges, and the start rule holds the ticket until then. Do not touch src/hscaffold/README.md, which is a container README. Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the SE exception bases and ExitCode",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/exceptions/test_base_exceptions.py",
      "tests/exceptions/test_enums.py"
    ],
    "brief": "Write the tests of the engine's three root exceptions and of the exit-code enum, before the code exists. The interface below fixes what you test.\n\nSpecifications:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 3: a cause and an action, one sentence per line ending with a full stop; exit code 1 for a failed run or check, 2 for a usage or configuration error.\n- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE names and exception shape.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Exit codes': 0, 1 and 2.\n\nWhat to write:\n1. tests/exceptions/test_base_exceptions.py, with one class TestBaseExceptions:\n   - SEException's EXIT_CODE is FAILURE, SEError's is FAILURE, SEInvalidModelException's is USAGE.\n   - SEError and SEInvalidModelException subclass SEException.\n   - cause and action are stored stripped.\n   - message is the cause, a newline, then the action, with no trailing newline.\n   - str(error) == error.message and error.args == (error.message,).\n   - exit_code returns the class's EXIT_CODE, and a subclass defined in the test that sets EXIT_CODE = ExitCode.USAGE reports USAGE.\n   - Each class can be raised and caught as SEException (pytest.raises with the exact class).\n   - Import the classes from the package: from hscaffold.exceptions import SEError, SEException, SEInvalidModelException.\n2. tests/exceptions/test_enums.py, with one class TestEnums:\n   - ExitCode has exactly SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n   - It is an IntEnum, its values are unique, and int(ExitCode.USAGE) == 2.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class per file, and no __init__.py.\n- Name tests as sentences.\n- Use pytest.mark.parametrize for cases of the same behaviour.\n- No mocks.\n- Start each file with from __future__ import annotations. Typing comes from the typing module (List, Optional), never with |.\n\nTKT-4: the files must load. The only expected collection error is the import of hscaffold.exceptions, which does not exist yet; report it.\n\nInterface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/exceptions/test_base_exceptions.py tests/exceptions/test_enums.py` fails only on the import of the not-yet-written module hscaffold.exceptions, and `uv run ruff check tests/exceptions` passes.",
    "interface": "Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Catalogue test over every exception class of the engine",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/exceptions/test_exception_catalog.py"
    ],
    "brief": "Write the catalogue test of acceptance criterion 6 of docs/tickets/T0.08/TICKET.md. It lists every exception class the engine defines and checks that 100 % of them start with SE and carry a cause, an action and an exit code.\n\nSpecifications:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), 'Measure' and 'Tests': a catalogue test lists every error class and checks each has a cause, an action and an exit code.\n- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE names.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), exit codes 1 and 2.\n\nWhat to write: tests/exceptions/test_exception_catalog.py, with one class TestExceptionCatalog.\n- Find the classes: import every module of the hscaffold package with pkgutil.walk_packages(hscaffold.__path__, \"hscaffold.\") and importlib.import_module. Collect, through inspect, every class that subclasses BaseException and whose __module__ starts with \"hscaffold\". Put this in a private method of the test class, because nothing may sit at module level.\n- The catalogue holds at least SEException, SEError and SEInvalidModelException.\n- Each class's name starts with \"SE\".\n- Each class subclasses SEException.\n- Each class's EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE.\n- Each class, built with a sample cause and action (for example \"Cannot read harness.yaml.\" and \"Fix the file, then run hscaffold again.\"):\n  - has a message whose lines are exactly the cause and then the action, each ending with a full stop;\n  - has an exit_code equal to its EXIT_CODE;\n  - gives str(error) == error.message.\n- When one class fails, the test names it in the assertion message.\n\nThe test must keep passing when later tickets add exception classes, with no change to it.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class, no __init__.py, test names as sentences.\n- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.\n- No mocks.\n\nTKT-4: the file must load. The only expected collection error is the import of hscaffold.exceptions, which does not exist yet; report it.\n\nInterface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/exceptions/test_exception_catalog.py` fails only on the import of the not-yet-written module hscaffold.exceptions, and `uv run ruff check tests/exceptions/test_exception_catalog.py` passes.",
    "interface": "Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of SecretMask, the log filter that masks typed secrets",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/test_secret_mask.py"
    ],
    "brief": "Write the tests of SecretMask, the logging.Filter that masks every secret registered with it, before the code exists. The interface below fixes what you test.\n\nSpecifications:\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2: the store registers each value it reads with a filter that masks it in every log handler.\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 4.\n- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure): no output holds a secret.\n\nWhat to write: tests/terminal/test_secret_mask.py, with one class TestSecretMask.\n- mask() with nothing registered returns the text unchanged.\n- A registered secret is replaced by MASK (\"***\") everywhere in the text, every occurrence.\n- Two secrets where one contains the other: the longer one is masked whole, and no fragment of it is left.\n- An empty or whitespace-only secret is ignored: mask() of any text is unchanged.\n- Registering the same value twice keeps one entry in .secrets.\n- filter() on a real logging.LogRecord whose msg is \"token %s\" with args (secret,):\n  - returns True;\n  - leaves record.getMessage() holding MASK and never the secret;\n  - leaves record.args empty.\n- filter() on a record with exc_info from a caught exception whose text holds the secret: the record's exc_text holds the traceback, masked.\n- End to end: attach the mask to a logging.StreamHandler writing to an io.StringIO, on a logger of your own (a unique name). Log the secret at DEBUG, INFO, WARNING and ERROR, and with logger.exception. The captured text holds MASK and never the secret.\n- register() logs at DEBUG but never the value: with caplog at DEBUG, no record holds the secret.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class, no __init__.py, test names as sentences.\n- Use parametrize for the levels.\n- No mocks: real LogRecords and real handlers. Remove the handlers you add.\n- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.\n\nTKT-4: the file must load. The only expected collection error is the import of hscaffold.terminal.secret_mask; report it.\n\nInterface (the tests and the code meet on it): hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):\n- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).\n  - MASK: ClassVar[str] = \"***\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).\n  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.\n  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.\n  - def filter(self, record: LogRecord) -> bool:\n    - sets record.msg = self.mask(record.getMessage()) and record.args = ();\n    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);\n    - then masks record.exc_text and record.stack_info when they are set;\n    - always returns True;\n    - never logs: it runs for every event, so its docstring carries the Notes bullet \"- Runs for every event: ...\".",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/terminal/test_secret_mask.py` fails only on the import of the not-yet-written module hscaffold.terminal.secret_mask, and `uv run ruff check tests/terminal/test_secret_mask.py` passes.",
    "interface": "hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):\n- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).\n  - MASK: ClassVar[str] = \"***\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).\n  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.\n  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.\n  - def filter(self, record: LogRecord) -> bool:\n    - sets record.msg = self.mask(record.getMessage()) and record.args = ();\n    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);\n    - then masks record.exc_text and record.stack_info when they are set;\n    - always returns True;\n    - never logs: it runs for every event, so its docstring carries the Notes bullet \"- Runs for every event: ...\".",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of LogSetup, the stderr logging set-up at HSCAFFOLD_LOG_LEVEL",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/test_log_setup.py"
    ],
    "brief": "Write the tests of LogSetup, before the code exists. LogSetup puts one stderr handler on the 'hscaffold' logger, at the level the environment variable HSCAFFOLD_LOG_LEVEL names, with WARNING as the default.\n\nSpecifications:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1 to 4.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams'.\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.\n- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).\n\nWhat to write: tests/terminal/test_log_setup.py, with one class TestLogSetup. Pass a plain dict as the environment, never os.environ.\n- level():\n  - {} gives logging.WARNING, and {\"HSCAFFOLD_LOG_LEVEL\": \"\"} gives WARNING too;\n  - each of DEBUG, INFO, WARNING, ERROR and CRITICAL gives its level (parametrize);\n  - \"debug\" and \" Debug \" give DEBUG;\n  - \"LOUD\" gives WARNING.\n- is_known(): True for unset, empty and the five names; False for \"LOUD\".\n- configure():\n  - returns a logging.StreamHandler named \"hscaffold-stderr\", whose stream is the sys.stderr of the time of the call (use capsys or capfd), whose formatter's format is FORMAT, and which carries the mask as a filter;\n  - sets logging.getLogger(\"hscaffold\").level to level();\n  - when called twice, leaves exactly one handler named \"hscaffold-stderr\" on that logger.\n- With capsys at the level ERROR, a DEBUG line from logging.getLogger(\"hscaffold.anything\") does not reach stderr, an ERROR line does, and stdout stays empty. At DEBUG, the DEBUG line reaches stderr as \"DEBUG hscaffold.anything: <message>\".\n- With an unknown value (\"LOUD\"), configure() writes exactly one WARNING line to stderr. The line names HSCAFFOLD_LOG_LEVEL and never holds \"LOUD\". The level stays WARNING.\n- A secret registered on the mask passed to LogSetup, then logged at DEBUG through a logger under \"hscaffold\", never appears on stderr, but \"***\" does.\n\nIsolation: write a fixture that, after each test, removes and closes every handler named \"hscaffold-stderr\" from logging.getLogger(\"hscaffold\") and restores its level. Configuring the 'hscaffold' logger otherwise leaks into other tests.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class, no __init__.py, test names as sentences.\n- Use parametrize, and no mocks.\n- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.\n\nTKT-4: the file must load. The only expected collection errors are the imports of hscaffold.terminal.log_setup and hscaffold.terminal.secret_mask; report them.\n\nInterface (the tests and the code meet on it): hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):\n- class LogSetup: the logging set-up of the engine: one stderr handler on the \"hscaffold\" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).\n  - VARIABLE: ClassVar[str] = \"HSCAFFOLD_LOG_LEVEL\"\n  - LOGGER_NAME: ClassVar[str] = \"hscaffold\"\n  - HANDLER_NAME: ClassVar[str] = \"hscaffold-stderr\"\n  - FORMAT: ClassVar[str] = \"%(levelname)s %(name)s: %(message)s\"\n  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING\n  - LEVELS: ClassVar[Dict[str, int]] = {\"CRITICAL\": logging.CRITICAL, \"DEBUG\": logging.DEBUG, \"ERROR\": logging.ERROR, \"INFO\": logging.INFO, \"WARNING\": logging.WARNING}\n  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.\n  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that \"debug\" and \" DEBUG \" are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.\n  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):\n    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;\n    - sets the logger's level to self.level();\n    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;\n    - leaves propagate unchanged and writes nothing to stdout;\n    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;\n    - returns the handler it added.\n\nUses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:\n- MASK: ClassVar[str] = \"***\";\n- __init__(self, logger: Optional[Logger] = None);\n- register(self, secret: str) -> None;\n- mask(self, text: str) -> str;\n- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/terminal/test_log_setup.py` fails only on the imports of the not-yet-written modules hscaffold.terminal.log_setup and hscaffold.terminal.secret_mask, and `uv run ruff check tests/terminal/test_log_setup.py` passes.",
    "interface": "hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):\n- class LogSetup: the logging set-up of the engine: one stderr handler on the \"hscaffold\" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).\n  - VARIABLE: ClassVar[str] = \"HSCAFFOLD_LOG_LEVEL\"\n  - LOGGER_NAME: ClassVar[str] = \"hscaffold\"\n  - HANDLER_NAME: ClassVar[str] = \"hscaffold-stderr\"\n  - FORMAT: ClassVar[str] = \"%(levelname)s %(name)s: %(message)s\"\n  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING\n  - LEVELS: ClassVar[Dict[str, int]] = {\"CRITICAL\": logging.CRITICAL, \"DEBUG\": logging.DEBUG, \"ERROR\": logging.ERROR, \"INFO\": logging.INFO, \"WARNING\": logging.WARNING}\n  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.\n  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that \"debug\" and \" DEBUG \" are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.\n  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):\n    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;\n    - sets the logger's level to self.level();\n    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;\n    - leaves propagate unchanged and writes nothing to stdout;\n    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;\n    - returns the handler it added.\n\nUses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:\n- MASK: ClassVar[str] = \"***\";\n- __init__(self, logger: Optional[Logger] = None);\n- register(self, secret: str) -> None;\n- mask(self, text: str) -> str;\n- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of ErrorReport, which turns an SE exception into stderr lines and an exit code",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/terminal/test_error_report.py"
    ],
    "brief": "Write the tests of ErrorReport, before the code exists. ErrorReport writes the cause and the action of an SE exception on stderr, one sentence per line with secrets masked, and returns its exit code. Its guard() runs a command callable and reports an SE exception that escapes it.\n\nSpecifications:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 4 and 6.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Errors' and 'Exit codes'.\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 3.\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 5.\n\nWhat to write: tests/terminal/test_error_report.py, with one class TestErrorReport. Use capsys.\n- write(SEError(\"Cannot write .claude/settings.json: permission denied.\", \"Fix the permission, then run hscaffold init again.\")):\n  - stderr is exactly the cause, a newline, the action and a newline;\n  - stdout is empty;\n  - it returns ExitCode.FAILURE.\n- write(SEInvalidModelException(...)) returns ExitCode.USAGE.\n- A secret registered on the mask and planted in the cause is printed as \"***\" and never as itself.\n- guard() with a callable that records its keyword arguments and returns: returns ExitCode.SUCCESS, and the callable got prog_name equal to the name given.\n- guard() with a callable that raises SEInvalidModelException: returns ExitCode.USAGE, and stderr holds the two lines.\n- guard() with a callable that raises SEError: returns ExitCode.FAILURE.\n- guard() with a callable that raises SystemExit(0): the SystemExit propagates (pytest.raises(SystemExit)).\n- guard() with a callable that raises ValueError: the ValueError propagates.\n- With caplog at DEBUG, write() logs the exception's type name and never its cause or action text.\n\nWrite the stand-in callables as methods of the test class or as small classes in their own helper file, since nothing may sit at module level. If you need a helper file, put it in the test class instead: this task owns only test_error_report.py.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class, no __init__.py, test names as sentences.\n- Use parametrize, and no mocks.\n- Assert the specific exception type.\n- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.\n\nTKT-4: the file must load. The only expected collection errors are the imports of hscaffold.terminal.error_report, hscaffold.terminal.secret_mask and hscaffold.exceptions; report them.\n\nInterface (the tests and the code meet on it): hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):\n- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).\n  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def write(self, error: SEException) -> ExitCode:\n    - writes self.mask.mask(error.cause) + \"\\n\" + self.mask.mask(error.action) + \"\\n\" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;\n    - logs at INFO the exception's type name and its exit code only, never its text;\n    - returns error.exit_code.\n  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:\n    - calls application(prog_name=name);\n    - returns ExitCode.SUCCESS when it returns;\n    - when it raises an SEException (any subclass), returns self.write(error);\n    - lets every other exception, SystemExit included, propagate unchanged.\n    - Imports no Typer, since Typer is imported only in commands/.\n\nUses:\n- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):\n  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f\"{cause}\\n{action}\"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.\n  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.\n- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = \"***\", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/terminal/test_error_report.py` fails only on the imports of the not-yet-written modules hscaffold.terminal.error_report, hscaffold.terminal.secret_mask and hscaffold.exceptions, and `uv run ruff check tests/terminal/test_error_report.py` passes.",
    "interface": "hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):\n- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).\n  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def write(self, error: SEException) -> ExitCode:\n    - writes self.mask.mask(error.cause) + \"\\n\" + self.mask.mask(error.action) + \"\\n\" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;\n    - logs at INFO the exception's type name and its exit code only, never its text;\n    - returns error.exit_code.\n  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:\n    - calls application(prog_name=name);\n    - returns ExitCode.SUCCESS when it returns;\n    - when it raises an SEException (any subclass), returns self.write(error);\n    - lets every other exception, SystemExit included, propagate unchanged.\n    - Imports no Typer, since Typer is imported only in commands/.\n\nUses:\n- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):\n  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f\"{cause}\\n{action}\"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.\n  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.\n- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = \"***\", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Child-process tests of hscaffold at several log levels and on a usage error",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/commands/test_log_levels.py"
    ],
    "brief": "Write the end-to-end tests of acceptance criteria 1, 2, 3 and 5 of docs/tickets/T0.08/TICKET.md. They run the installed console script hscaffold as a child process, the way tests/commands/test_second_run.py does: read it, but do not change it, because T0.05 holds it.\n\nSpecifications:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1, 2, 3 and 5, and 'Tests': tests/commands/ runs each command at two levels and compares stdout.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams', 'Exit codes' and 'Tests'.\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criterion 3.\n\nWhat to write: tests/commands/test_log_levels.py, with one class TestLogLevels.\n- Find the script with shutil.which(\"hscaffold\", path=sysconfig.get_path(\"scripts\")) and run it with subprocess.run in tmp_path, with capture_output and a timeout.\n- Build the environment from a copy of os.environ with HSCAFFOLD_LOG_LEVEL removed, plus NO_COLOR=1, COLUMNS=120 and TERM=dumb. Then set HSCAFFOLD_LOG_LEVEL per case.\n- Criterion 1: for --version and --help (parametrize), stdout at DEBUG and stdout at ERROR are byte-for-byte equal and the exit codes are 0. stderr at DEBUG holds at least one line that starts with \"DEBUG hscaffold\", and stderr at ERROR is empty.\n- Criterion 2: with the variable unset, --version writes nothing to stderr and exits 0.\n- INFO: --version at INFO writes at least one line that starts with \"INFO \" and no line that starts with \"DEBUG \".\n- Lower case: \"debug\" behaves as DEBUG.\n- Criterion 3: with HSCAFFOLD_LOG_LEVEL=LOUD, --version exits 0, and its stdout equals the stdout of the run with the variable unset. stderr holds exactly one line, which starts with \"WARNING \", holds \"HSCAFFOLD_LOG_LEVEL\" and does not hold \"LOUD\".\n- Criterion 5: hscaffold --no-such-option exits 2, and stdout is empty at DEBUG and at ERROR.\n\nThe file imports no new hscaffold module, so it collects now. Its tests fail until K11 wires the logging set-up into HscaffoldCommand.main.\n\nKeep tests/commands/ at five Python files: this is the only new file there.\n\nRules (AGENT.md 'Tests'):\n- One Test<Subject> class, no __init__.py, test names as sentences.\n- Use parametrize, and no mocks.\n- Typing comes from the typing module, never with |, and from __future__ import annotations comes first.\n\nInterface (the tests and the code meet on it): hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = \"hscaffold\", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.\n- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).\n- The console script stays hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\".\n\nModules it uses:\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = \"***\".\n- hscaffold.terminal.log_setup.LogSetup:\n  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);\n  - configure(self) -> logging.Handler;\n  - VARIABLE = \"HSCAFFOLD_LOG_LEVEL\", LOGGER_NAME = \"hscaffold\", FORMAT = \"%(levelname)s %(name)s: %(message)s\" and DEFAULT_LEVEL = logging.WARNING.\n- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.\n- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n\nObservable behaviour of the installed console script hscaffold:\n- The stdout of --version (\"hscaffold <version>\\n\") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.\n- stderr lines read \"<LEVEL> <logger name>: <message>\".\n- With the variable unset, --version writes nothing to stderr and exits 0.\n- At DEBUG, stderr holds DEBUG lines of loggers under \"hscaffold\". At ERROR, stderr is empty for --version.\n- A level name is read case-insensitively.\n- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.\n- An unknown option exits 2 with nothing on stdout.",
    "done_when": "`uv run --all-packages pytest --collect-only -q tests/commands/test_log_levels.py` collects with no error, and `uv run ruff check tests/commands/test_log_levels.py` passes; the tests fail on the current code because hscaffold does not read HSCAFFOLD_LOG_LEVEL yet.",
    "interface": "hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = \"hscaffold\", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.\n- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).\n- The console script stays hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\".\n\nModules it uses:\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = \"***\".\n- hscaffold.terminal.log_setup.LogSetup:\n  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);\n  - configure(self) -> logging.Handler;\n  - VARIABLE = \"HSCAFFOLD_LOG_LEVEL\", LOGGER_NAME = \"hscaffold\", FORMAT = \"%(levelname)s %(name)s: %(message)s\" and DEFAULT_LEVEL = logging.WARNING.\n- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.\n- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n\nObservable behaviour of the installed console script hscaffold:\n- The stdout of --version (\"hscaffold <version>\\n\") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.\n- stderr lines read \"<LEVEL> <logger name>: <message>\".\n- With the variable unset, --version writes nothing to stderr and exits 0.\n- At DEBUG, stderr holds DEBUG lines of loggers under \"hscaffold\". At ERROR, stderr is empty for --version.\n- A level name is read case-insensitively.\n- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.\n- An unknown option exits 2 with nothing on stdout.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "The hscaffold.exceptions package: ExitCode and the three SE roots",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K02"
    ],
    "files": [
      "src/hscaffold/exceptions/__init__.py",
      "src/hscaffold/exceptions/base_exceptions.py",
      "src/hscaffold/exceptions/enums.py"
    ],
    "brief": "Create the package src/hscaffold/exceptions/ exactly as the interface below says, so that the tests of K01 (tests/exceptions/test_base_exceptions.py, tests/exceptions/test_enums.py) and K02 (tests/exceptions/test_exception_catalog.py) pass.\n\nSpecifications:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md): a cause and an action, one sentence per line, and an exit code.\n- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md): SE exceptions as the coding rules shape them.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): exit codes 0, 1 and 2.\n- The repository layout (docs/specs/03-technical/repository-layout.md).\n\nAGENT.md rules that apply:\n- The three roots live only in src/hscaffold/exceptions/base_exceptions.py (the Harness-Scaffold section, 'Exceptions').\n- exceptions/__init__.py re-exports every exception through a sorted __all__, with no group comments.\n- ExitCode goes in enums.py with @unique, and its members are listed under Attributes:.\n- Each class and method has a Google docstring, with every attribute (the ClassVars included) under Attributes:.\n- Exceptions are data holders: they never log.\n- Typing comes from the typing module (ClassVar), never with |, and nothing sits at module level but imports, classes and __all__.\n- from __future__ import annotations comes first, with the import group comments in the non-init files.\n- Write in British English, with no em dash.\n\nThe clean fixture tests/conventions/fixtures/clean/src/hscaffold/exceptions/ shows the expected shape. Read it, but do not change it.\n\nInterface (the tests and the code meet on it): Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "done_when": "`uv run pytest tests/exceptions -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/exceptions tests/exceptions` and `uv run ruff format --check src/hscaffold/exceptions` pass, and `uv run mypy src/hscaffold/exceptions` reports no error.",
    "interface": "Package hscaffold.exceptions (src/hscaffold/exceptions/):\n- Import the roots from the package: `from hscaffold.exceptions import SEError, SEException, SEInvalidModelException`. Its __init__.py re-exports them with __all__ = [\"SEError\", \"SEException\", \"SEInvalidModelException\"].\n- Import the enum from its module: `from hscaffold.exceptions.enums import ExitCode`.\n\nhscaffold.exceptions.enums (src/hscaffold/exceptions/enums.py):\n- @unique class ExitCode(IntEnum): the exit code of a command (I-T01-01). It has exactly three members:\n  - SUCCESS = 0: the command did what it was asked.\n  - FAILURE = 1: the work failed or a check found a problem.\n  - USAGE = 2: the input is invalid (a configuration, an option, a folder).\n\nhscaffold.exceptions.base_exceptions (src/hscaffold/exceptions/base_exceptions.py), the only file that holds the three roots:\n- class SEException(Exception): the root of every exception of the engine.\n  - EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE\n  - def __init__(self, cause: str, action: str) -> None: sets self.cause = cause.strip() and self.action = action.strip(), then calls super().__init__(self.message), so that str(error) == error.message and error.args == (error.message,). It raises nothing, logs nothing and validates nothing.\n  - cause (str): one sentence that names the file, key, tool or value involved, ending with a full stop.\n  - action (str): one sentence that says what to do next, ending with a full stop.\n  - @property def exit_code(self) -> ExitCode: returns type(self).EXIT_CODE.\n  - @property def message(self) -> str: returns f\"{self.cause}\\n{self.action}\": one sentence per line, no trailing newline.\n- class SEError(SEException): the base of every error family SE<Domain>Error (a failed run or check). EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n- class SEInvalidModelException(SEException): the base of every SEInvalid<Model>Exception (an invalid configuration or input). EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE.\n\nContract of every exception class of the engine, which the catalogue test checks on every class found under the hscaffold package:\n- its name starts with SE;\n- it subclasses SEException;\n- it keeps the constructor (cause: str, action: str);\n- its EXIT_CODE is ExitCode.FAILURE or ExitCode.USAGE, never ExitCode.SUCCESS.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "SecretMask: the log filter that masks registered secrets",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/terminal/secret_mask.py"
    ],
    "brief": "Write src/hscaffold/terminal/secret_mask.py exactly as the interface below says, so that tests/terminal/test_secret_mask.py (written by K03) passes.\n\nSpecifications:\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 4.\n- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).\n\nAGENT.md rules that apply:\n- One class per file, with the logger as the last constructor argument, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.\n- The banners 'Internal Helpers Methods' then 'Publicly Exposed Methods'.\n- A Google docstring on the class and every method, with every attribute under Attributes:, and Args:, Returns: and Raises: where they apply.\n- Lazy log arguments, and never a secret in a log.\n- **filter() and mask() must never log**: a filter that logs feeds its own handler. Mark them as running for every event with the Notes: bullet \"- Runs for every event: ...\" so that the silent-function rule exempts them.\n- Typing comes from the typing module (Set, ClassVar, Optional), never with |, Any or object.\n- The import group comments, British English and no em dash.\n\nmypy: logging.Filter.filter in typeshed returns Union[bool, LogRecord]. Returning bool is a valid narrowing, and needs no ignore.\n\nThe folder src/hscaffold/terminal/ holds version_flag.py (T0.05). After K08, K09 and K10 it holds four Python files, under the limit of five.\n\nInterface (the tests and the code meet on it): hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):\n- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).\n  - MASK: ClassVar[str] = \"***\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).\n  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.\n  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.\n  - def filter(self, record: LogRecord) -> bool:\n    - sets record.msg = self.mask(record.getMessage()) and record.args = ();\n    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);\n    - then masks record.exc_text and record.stack_info when they are set;\n    - always returns True;\n    - never logs: it runs for every event, so its docstring carries the Notes bullet \"- Runs for every event: ...\".",
    "done_when": "`uv run pytest tests/terminal/test_secret_mask.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/secret_mask.py` and `uv run ruff format --check src/hscaffold/terminal/secret_mask.py` pass, and `uv run mypy src/hscaffold/terminal/secret_mask.py` reports no error.",
    "interface": "hscaffold.terminal.secret_mask (src/hscaffold/terminal/secret_mask.py):\n- class SecretMask(logging.Filter): masks every registered secret in a log record and in a text (REQ-T08-03, criterion 2).\n  - MASK: ClassVar[str] = \"***\"\n  - def __init__(self, logger: Optional[Logger] = None) -> None: calls super().__init__(), then sets self.secrets: Set[str] = set() and self.logger = logger if logger else getLogger(__name__).\n  - def register(self, secret: str) -> None: adds secret to self.secrets. An empty or whitespace-only string is ignored, and the same value given twice is kept once. Logs at DEBUG the number of characters only, never the value.\n  - def mask(self, text: str) -> str: returns text with every occurrence of every registered secret replaced by MASK, the longest secrets first. Returns text unchanged when nothing is registered. Never logs.\n  - def filter(self, record: LogRecord) -> bool:\n    - sets record.msg = self.mask(record.getMessage()) and record.args = ();\n    - when record.exc_info is set and record.exc_text is empty, sets record.exc_text = logging.Formatter().formatException(record.exc_info);\n    - then masks record.exc_text and record.stack_info when they are set;\n    - always returns True;\n    - never logs: it runs for every event, so its docstring carries the Notes bullet \"- Runs for every event: ...\".",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "LogSetup: one stderr handler at the level HSCAFFOLD_LOG_LEVEL names",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08"
    ],
    "files": [
      "src/hscaffold/terminal/log_setup.py"
    ],
    "brief": "Write src/hscaffold/terminal/log_setup.py exactly as the interface below says, so that tests/terminal/test_log_setup.py (written by K04) passes. It builds on SecretMask (K08).\n\nSpecifications:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1 to 4: logs on stderr, WARNING by default, an unknown name warns and keeps WARNING, no secret in a log line.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams'.\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 2.\n- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure): the warning on an unknown level never quotes the value typed.\n\nAGENT.md rules that apply:\n- One class per file, with the logger last in the constructor, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.\n- Constants as ClassVar in UPPER_CASE above the constructor.\n- The banners, with the sync methods before any async one.\n- A Google docstring on everything, with Args:, Returns: and Attributes:.\n- Lazy log arguments. A message of two sentences follows the 'Messages' shape: one sentence per source line, and the first line ends with `# noqa: E501`.\n- Every function of several statements logs at the levels that apply (DEBUG for the level chosen).\n- Use match/case where you branch on a value, Mapping, Dict and Optional from typing, and never |, Any or object.\n- Write nothing to stdout, and never print.\n\nConfigure only the \"hscaffold\" logger, never the root logger, so that pytest's caplog keeps working.\n\nInterface (the tests and the code meet on it): hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):\n- class LogSetup: the logging set-up of the engine: one stderr handler on the \"hscaffold\" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).\n  - VARIABLE: ClassVar[str] = \"HSCAFFOLD_LOG_LEVEL\"\n  - LOGGER_NAME: ClassVar[str] = \"hscaffold\"\n  - HANDLER_NAME: ClassVar[str] = \"hscaffold-stderr\"\n  - FORMAT: ClassVar[str] = \"%(levelname)s %(name)s: %(message)s\"\n  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING\n  - LEVELS: ClassVar[Dict[str, int]] = {\"CRITICAL\": logging.CRITICAL, \"DEBUG\": logging.DEBUG, \"ERROR\": logging.ERROR, \"INFO\": logging.INFO, \"WARNING\": logging.WARNING}\n  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.\n  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that \"debug\" and \" DEBUG \" are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.\n  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):\n    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;\n    - sets the logger's level to self.level();\n    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;\n    - leaves propagate unchanged and writes nothing to stdout;\n    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;\n    - returns the handler it added.\n\nUses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:\n- MASK: ClassVar[str] = \"***\";\n- __init__(self, logger: Optional[Logger] = None);\n- register(self, secret: str) -> None;\n- mask(self, text: str) -> str;\n- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.",
    "done_when": "`uv run pytest tests/terminal/test_log_setup.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/log_setup.py` and `uv run ruff format --check src/hscaffold/terminal/log_setup.py` pass, and `uv run mypy src/hscaffold/terminal/log_setup.py` reports no error.",
    "interface": "hscaffold.terminal.log_setup (src/hscaffold/terminal/log_setup.py):\n- class LogSetup: the logging set-up of the engine: one stderr handler on the \"hscaffold\" logger, at the level HSCAFFOLD_LOG_LEVEL names (REQ-T01-04).\n  - VARIABLE: ClassVar[str] = \"HSCAFFOLD_LOG_LEVEL\"\n  - LOGGER_NAME: ClassVar[str] = \"hscaffold\"\n  - HANDLER_NAME: ClassVar[str] = \"hscaffold-stderr\"\n  - FORMAT: ClassVar[str] = \"%(levelname)s %(name)s: %(message)s\"\n  - DEFAULT_LEVEL: ClassVar[int] = logging.WARNING\n  - LEVELS: ClassVar[Dict[str, int]] = {\"CRITICAL\": logging.CRITICAL, \"DEBUG\": logging.DEBUG, \"ERROR\": logging.ERROR, \"INFO\": logging.INFO, \"WARNING\": logging.WARNING}\n  - def __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__); self.environment = the environment given, or os.environ when it is None; self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def is_known(self) -> bool: True when VARIABLE is unset, or empty after strip(), or names a key of LEVELS after strip().upper(). False otherwise.\n  - def level(self) -> int: the level VARIABLE names, after strip().upper(), so that \"debug\" and \" DEBUG \" are DEBUG. DEFAULT_LEVEL when the variable is unset, empty or unknown.\n  - def configure(self) -> logging.Handler, on logging.getLogger(LOGGER_NAME):\n    - removes and closes every handler whose name is HANDLER_NAME, so that configuring twice leaves exactly one;\n    - sets the logger's level to self.level();\n    - adds one logging.StreamHandler(sys.stderr), using the sys.stderr of the time of the call, named HANDLER_NAME, with logging.Formatter(FORMAT) and self.mask as its filter;\n    - leaves propagate unchanged and writes nothing to stdout;\n    - then, when not self.is_known(), logs one WARNING through self.logger that names VARIABLE, says WARNING is kept and lists the level names. It never quotes the value of the variable;\n    - returns the handler it added.\n\nUses hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has:\n- MASK: ClassVar[str] = \"***\";\n- __init__(self, logger: Optional[Logger] = None);\n- register(self, secret: str) -> None;\n- mask(self, text: str) -> str;\n- filter(self, record: LogRecord) -> bool, which masks every registered secret in the record and always returns True.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "ErrorReport: SE exceptions become a cause, an action and an exit code",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/terminal/error_report.py"
    ],
    "brief": "Write src/hscaffold/terminal/error_report.py exactly as the interface below says, so that tests/terminal/test_error_report.py (written by K05) passes. It builds on hscaffold.exceptions (K07) and SecretMask (K08).\n\nSpecifications:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criteria 1 to 4 and 6: a cause and an action, one sentence per line on stderr, exit code 1 or 2, and a quoted value that is never a secret.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Errors': an SE exception is turned into the message and the code on the command path only, never by a pack or an adapter.\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), criterion 3.\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criterion 5.\n\nRules that apply:\n- **No Typer import here**: Typer is imported only in src/hscaffold/commands/ (the command-line-library rule). guard() takes any callable.\n- **No method named run, start or stop**: the runnable-lifecycle rule would ask for a Runnable base.\n- AGENT.md: catch the specific type (except SEException as error).\n- Log the type name only, never the exception's text, because it could quote a typed value (AGENT.md 'Logging', NFR-SEC-02).\n- One class per file, with the logger last in the constructor, assigned with exactly `self.logger = logger if logger else getLogger(__name__)`.\n- The banners, Google docstrings with Args: and Returns:, typing from the typing module (Callable, Optional), never |, Any or object, and the import group comments.\n- Never print: write to sys.stderr.\n- Unexpected exceptions, which are not SE exceptions, are left to propagate. Their one-line message and --debug are out of scope (TICKET.md, 'Assumptions').\n\nInterface (the tests and the code meet on it): hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):\n- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).\n  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def write(self, error: SEException) -> ExitCode:\n    - writes self.mask.mask(error.cause) + \"\\n\" + self.mask.mask(error.action) + \"\\n\" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;\n    - logs at INFO the exception's type name and its exit code only, never its text;\n    - returns error.exit_code.\n  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:\n    - calls application(prog_name=name);\n    - returns ExitCode.SUCCESS when it returns;\n    - when it raises an SEException (any subclass), returns self.write(error);\n    - lets every other exception, SystemExit included, propagate unchanged.\n    - Imports no Typer, since Typer is imported only in commands/.\n\nUses:\n- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):\n  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f\"{cause}\\n{action}\"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.\n  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.\n- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = \"***\", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.",
    "done_when": "`uv run pytest tests/terminal/test_error_report.py -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/terminal/error_report.py` and `uv run ruff format --check src/hscaffold/terminal/error_report.py` pass, and `uv run mypy src/hscaffold/terminal/error_report.py` reports no error.",
    "interface": "hscaffold.terminal.error_report (src/hscaffold/terminal/error_report.py):\n- class ErrorReport: turns an SE exception of the engine into its message on stderr and its exit code (REQ-T09-06, I-T01-01).\n  - def __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None: sets self.logger = logger if logger else getLogger(__name__) and self.mask = the mask given, or SecretMask(self.logger) when it is None.\n  - def write(self, error: SEException) -> ExitCode:\n    - writes self.mask.mask(error.cause) + \"\\n\" + self.mask.mask(error.action) + \"\\n\" to sys.stderr (the sys.stderr of the time of the call), and nothing to stdout;\n    - logs at INFO the exception's type name and its exit code only, never its text;\n    - returns error.exit_code.\n  - def guard(self, application: Callable[..., None], name: str) -> ExitCode:\n    - calls application(prog_name=name);\n    - returns ExitCode.SUCCESS when it returns;\n    - when it raises an SEException (any subclass), returns self.write(error);\n    - lets every other exception, SystemExit included, propagate unchanged.\n    - Imports no Typer, since Typer is imported only in commands/.\n\nUses:\n- hscaffold.exceptions (from hscaffold.exceptions import SEError, SEException, SEInvalidModelException):\n  - SEException(Exception) has the constructor (cause: str, action: str), which strips both; the attributes cause and action; the properties exit_code -> ExitCode (type(self).EXIT_CODE) and message -> str (f\"{cause}\\n{action}\"); and EXIT_CODE: ClassVar[ExitCode] = ExitCode.FAILURE.\n  - SEError(SEException) has EXIT_CODE = ExitCode.FAILURE.\n  - SEInvalidModelException(SEException) has EXIT_CODE = ExitCode.USAGE.\n- hscaffold.exceptions.enums.ExitCode, an @unique IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), which has MASK: ClassVar[str] = \"***\", __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and filter(self, record: LogRecord) -> bool.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "README and graph of src/hscaffold/exceptions/",
    "agent": "doc-writer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/exceptions/README.md",
      "src/hscaffold/exceptions/.graphify/"
    ],
    "brief": "Write the README of the new package src/hscaffold/exceptions/ in the shape of the root README, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md). Draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/exceptions`.\n\nUse src/hscaffold/terminal/README.md as the model of the sections: header, status note, table of contents, overview with a 'Delivers | Specification' table, business logic, how it works with a Mermaid diagram, code graph, structure, usage, testing, related documentation.\n\nThe README explains:\n- the three roots: SEException, then SEError for a failed run or check (exit 1), then SEInvalidModelException for an invalid configuration or input (exit 2);\n- ExitCode (0, 1, 2);\n- the message shape: a cause that names the file, key, tool or value, then an action, one sentence per line;\n- how a new family is added in exceptions/<domain>_errors.py or exceptions/<model>_exceptions.py and re-exported by __init__.py;\n- the catalogue test, tests/exceptions/test_exception_catalog.py, which checks every class.\n\nLink these pages by ID:\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);\n- REQ-T01-06 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md);\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);\n- the repository layout (docs/specs/03-technical/repository-layout.md).\n\nDo not touch src/hscaffold/README.md: it is a container README that `ticket_tree.py integrate` redraws. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/exceptions` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Wire the logging set-up and the error report into HscaffoldCommand.main",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/commands/hscaffold_command.py"
    ],
    "brief": "Change only HscaffoldCommand.main in src/hscaffold/commands/hscaffold_command.py, as the interface below says, so that the installed hscaffold logs to stderr at HSCAFFOLD_LOG_LEVEL and ends with the exit code of an SE exception. tests/commands/test_log_levels.py (K06) must then pass.\n\nThe tests T0.05 wrote must keep passing: tests/commands/test_console_script.py, test_hscaffold_command.py and test_second_run.py. For example, --version writes nothing to stderr when the variable is unset.\n\nThis file is held by T0.05, which is committed on feature/tickets and not merged yet. The start rule (TKT-16) holds the ticket until T0.05 is merged, so the file is free when this task runs.\n\nSpecifications:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), criteria 1, 2, 3 and 5.\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), 'Streams', 'Exit codes', 'Errors' and 'Implementations'.\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), criterion 3.\n\nRules that apply:\n- **A command class holds no logic**: no if, loop, try, with or comprehension, outside the logger default of __init__ (the command-logic rule in AGENT.md's Harness-Scaffold section).\n- Nothing reads sys.argv: Typer's entry does. sys.exit is allowed.\n- Keep the class layout, the banners and the docstrings. Update main's docstring with a Notes: section on the streams and the exit codes.\n- Keep the import group comments.\n- Do not change pyproject.toml: the console script stays the same.\n\nInterface (the tests and the code meet on it): hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = \"hscaffold\", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.\n- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).\n- The console script stays hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\".\n\nModules it uses:\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = \"***\".\n- hscaffold.terminal.log_setup.LogSetup:\n  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);\n  - configure(self) -> logging.Handler;\n  - VARIABLE = \"HSCAFFOLD_LOG_LEVEL\", LOGGER_NAME = \"hscaffold\", FORMAT = \"%(levelname)s %(name)s: %(message)s\" and DEFAULT_LEVEL = logging.WARNING.\n- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.\n- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n\nObservable behaviour of the installed console script hscaffold:\n- The stdout of --version (\"hscaffold <version>\\n\") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.\n- stderr lines read \"<LEVEL> <logger name>: <message>\".\n- With the variable unset, --version writes nothing to stderr and exits 0.\n- At DEBUG, stderr holds DEBUG lines of loggers under \"hscaffold\". At ERROR, stderr is empty for --version.\n- A level name is read case-insensitively.\n- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.\n- An unknown option exits 2 with nothing on stdout.",
    "done_when": "`uv run pytest tests/commands -n 2`, `uv run pytest tests/terminal -n 2` and `uv run pytest tests/conventions -n 2` pass, `uv run ruff check src/hscaffold/commands` and `uv run ruff format --check src/hscaffold/commands/hscaffold_command.py` pass, and `uv run mypy src/hscaffold` reports no error.",
    "interface": "hscaffold.commands.hscaffold_command.HscaffoldCommand comes from T0.05. Its NAME = \"hscaffold\", its __init__(self, version: Optional[PackageVersion] = None, logger: Optional[Logger] = None), its application(self) -> typer.Typer and its _root stay unchanged.\n- @classmethod def main(cls) -> None: mask = SecretMask(); LogSetup(mask=mask).configure(); sys.exit(ErrorReport(mask).guard(cls().application(), cls.NAME)). It holds no branch, loop, try, with or comprehension (the command-logic rule).\n- The console script stays hscaffold = \"hscaffold.commands.hscaffold_command:HscaffoldCommand.main\".\n\nModules it uses:\n- hscaffold.terminal.secret_mask.SecretMask(logging.Filter), with __init__(self, logger: Optional[Logger] = None), register(self, secret: str) -> None, mask(self, text: str) -> str and MASK = \"***\".\n- hscaffold.terminal.log_setup.LogSetup:\n  - __init__(self, environment: Optional[Mapping[str, str]] = None, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None);\n  - configure(self) -> logging.Handler;\n  - VARIABLE = \"HSCAFFOLD_LOG_LEVEL\", LOGGER_NAME = \"hscaffold\", FORMAT = \"%(levelname)s %(name)s: %(message)s\" and DEFAULT_LEVEL = logging.WARNING.\n- hscaffold.terminal.error_report.ErrorReport, with __init__(self, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) and guard(self, application: Callable[..., None], name: str) -> ExitCode.\n- hscaffold.exceptions.enums.ExitCode, an IntEnum with SUCCESS = 0, FAILURE = 1 and USAGE = 2.\n\nObservable behaviour of the installed console script hscaffold:\n- The stdout of --version (\"hscaffold <version>\\n\") and of --help is the same bytes at every HSCAFFOLD_LOG_LEVEL.\n- stderr lines read \"<LEVEL> <logger name>: <message>\".\n- With the variable unset, --version writes nothing to stderr and exits 0.\n- At DEBUG, stderr holds DEBUG lines of loggers under \"hscaffold\". At ERROR, stderr is empty for --version.\n- A level name is read case-insensitively.\n- An unknown value gives exactly one WARNING line on stderr, which names HSCAFFOLD_LOG_LEVEL and never the value, and --version still exits 0.\n- An unknown option exits 2 with nothing on stdout.",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "Update the README and graph of src/hscaffold/terminal/",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/terminal/README.md",
      "src/hscaffold/terminal/.graphify/"
    ],
    "brief": "Update src/hscaffold/terminal/README.md for the three new modules, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/terminal`.\n\nThe new modules are:\n- secret_mask.py: SecretMask, the log filter that masks registered secrets as \"***\";\n- log_setup.py: LogSetup, one stderr handler on the 'hscaffold' logger at HSCAFFOLD_LOG_LEVEL, WARNING by default, with a warning and WARNING kept on an unknown name;\n- error_report.py: ErrorReport, which writes the cause and action of an SE exception on stderr and returns its exit code, and whose guard() runs the Typer application.\n\nUpdate these parts of the README:\n- the status note (T0.08 adds them, and T0.09 brings the rich kit and the colour rules);\n- the 'Delivers | Specification' table;\n- the business logic (stdout is the same at every log level; no secret in a log or an error);\n- the Mermaid diagram and its steps;\n- the structure tree;\n- the usage, for example `HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version`;\n- the related documentation.\n\nLink these pages by ID:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);\n- REQ-T08-03 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md);\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);\n- NFR-SEC-02 (docs/specs/05-non-functional/security.md#measure).\n\nThis README is held by T0.05 until T0.05 merges, and the start rule holds the ticket until then. Do not touch src/hscaffold/README.md, which is a container README. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/terminal` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Update the README and graph of src/hscaffold/commands/",
    "agent": "doc-writer",
    "depends_on": [
      "K11"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/"
    ],
    "brief": "Update src/hscaffold/commands/README.md for the new HscaffoldCommand.main, following the readme skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.\n\nHscaffoldCommand.main now does three things:\n- builds one SecretMask;\n- configures logging with LogSetup (stderr, at HSCAFFOLD_LOG_LEVEL, WARNING by default);\n- runs the Typer application through ErrorReport.guard and exits with its code: 0, 1 for a failed run or check, 2 for a usage or configuration error.\n\nThe command class still holds no logic.\n\nUpdate the how-it-works steps and Mermaid diagram, the business logic (stdout is the same at every log level), the usage (`HSCAFFOLD_LOG_LEVEL=DEBUG uv run hscaffold --version`) and the related documentation.\n\nLink these pages by ID:\n- REQ-T01-04 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);\n- REQ-T09-06 (docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md);\n- I-T01-01 (docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\nThis README is held by T0.05 until T0.05 merges, and the start rule holds the ticket until then. Do not touch src/hscaffold/README.md, which is a container README. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
