# 🎫 T4.01 plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
- [📌 REQ-T08-02](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md)
- [📌 REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)
- [📜 D19](../../specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [⚙️ T8 Credentials and safety](../../specs/03-technical/t08-credentials-and-safety/README.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [🔐 Security](../../specs/05-non-functional/security.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [📌 REQ-T08-04](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md#epics)
<!-- /ticket:specs -->

## 📑 Summary

T4.01 builds the credential store on the operating system's keyring. An environment variable overrides the keyring, and the store masks every token it reads. It also adds `hscaffold credentials set|show|remove`.

The plan has 17 tasks:

- **K01:** adds the `keyring` dependency to `pyproject.toml` and `uv.lock`. These two files go to one task, as LV-P0-02 requires. It follows K03, whose stand-in keyrings are the first tests that need the library.
- **Test-writers, all in wave 1:**
  - K02: the credential models.
  - K03: stand-in keyrings, shared test helpers.
  - K04: the store.
  - K05: the manager.
  - K06: the command.
  - K07: the DEBUG leak test, with forced failures.
  - K08: the `harness.yaml` refusal (AC7). It runs against code that already exists.
  - K09: the real-keyring round trip and the test of its CI job.
- **Implementers:**
  - K10: the models in `models/credentials/`.
  - K11: the store and its error family in `credentials/`.
  - K12: the manager, which prints through the terminal kit.
  - K13: the Typer command class and its registration in `hscaffold.py`.
  - K14: a `keyring` CI job on the three systems.
- **Doc-writers:** K15, K16 and K17 write the READMEs and graphs of `credentials/`, `commands/` and `.github/workflows/`. The container READMEs (`src/hscaffold/`, `src/hscaffold/models/`, `tests/`) belong to no task.

`src/hscaffold/commands` holds 5 of 5 files and `tests/commands` holds 5. So the command goes in a sub-folder, `commands/credentials/credentials.py`, and its tests go in `tests/commands/credentials/`.

Every task that touches the new code pins one interface, written out in full in each. It covers:

- `CredentialName` and `CredentialSource`.
- `CredentialToken`, with a `SecretStr` value, `variable_of`, `masked` and `secret`.
- The `SECredential*Error` family.
- `CredentialStore`: `read_token`, `save_token` and `delete_token`. It reads the variable first, only falls back to the keyring when the variable is unset, and registers each token with the logger's `SecretMask`.
- `CredentialStore` also prints, as one class per entity: `set_token`, `show_token` and `remove_token`. There is no `CredentialManager`.
- `CredentialsCommand`, whose `set` prompts for the token with `typer.prompt(hide_input=True)`.
- The test helpers `StandInKeyring` and `RefusingKeyring`.

No other ticket is open, so no file is held elsewhere.

## 🧐 Assumptions

- The name `hscaffold credentials` with `set`, `show`, `remove`, the keyring service `hscaffold`, the credential names and the variable `HSCAFFOLD_<NAME>_TOKEN` are Proposed in the specs and roadmap row; fixed as written, to be confirmed by the owner.
- An empty environment variable is treated as not set, with a warning naming the variable (Proposed in REQ-T08-02).
- The token prefixes `harness.yaml` refuses (Proposed in REQ-T08-03) are the hosts' documented ones; a `-key` field naming a keyring entry stays allowed (Proposed in BR-F1-06).
- The `hscaffold doctor` report of the source in use is not built here; the source is exposed through the store and `credentials show` only.
- The default test suite uses a stand-in keyring; the real keyring runs only in the CI jobs of the three systems.
- The check_ticket.py script was not run by me; the workflow runs it. No screen page exists for this ticket, so it says No screen (it changes no front end).
- The command class lives at src/hscaffold/commands/credentials/credentials.py, not at commands/credentials.py as TICKET.md words it. commands/ already holds 5 of 5 Python files (planner facts), and the folder limit rule wins. Its tests are in tests/commands/credentials/, because tests/commands also holds 5 files.
- `credentials show` masks the token completely (CredentialToken.MASK = "********") and shows no character of it. The specifications say only 'masked, never in full', and showing nothing is the most conservative reading. The source and the variable name are printed beside it.
- Acceptance criterion 7 is already met by existing code: HarnessSection refuses a key naming a credential (T0.06), and CredentialScan with TokenCheck refuses a token-looking value when `init --config` replays a file (T2.08). This ticket adds acceptance tests only (K08) and changes neither models/config nor modules/setup/tokens. Moving the prefix check into the model would replace SESetupReplayCredentialError with SEHarnessConfigCredential in existing replay and credential-scan tests outside this ticket's areas.
- When no masks are given, the store finds the SecretMask filters on the handlers of the `hscaffold` logger (LogSetup) at each registration. Adapters that build their own CredentialStore later therefore mask their tokens with no wiring, and ErrorReport, which shares that mask, masks the error output too.
- The store resolves keyring.get_keyring() lazily at the first keyring call. So `hscaffold --version` and `--help` never load a backend, and a set variable never touches the keyring (REQ-T08-02: 0 keyring calls).
- `set` reads the token with typer.prompt(hide_input=True) inside the command class, because Typer may be imported only in commands/. The token is never an option or an argument, so it never reaches the shell history.
- SECredentialEmptyError exits 2 (an invalid input, like SEInvalidModelException). SECredentialMissingError and SECredentialKeyringError exit 1, the SEError default.
- `credentials remove` removes only the keyring entry. It never unsets or reads the environment variable.
- The real-keyring round trip runs only when HSCAFFOLD_REAL_KEYRING=1, in a new `keyring` CI job on the systems the scope job gives. On Linux it uses gnome-keyring under dbus-run-session. The variable name and the job are the plan's choice: no specification names them.
- The stand-in keyrings of the default suite are real implementations of keyring.backend.KeyringBackend, as AGENT.md forbids unittest.mock. The 'no Secret Service' case uses keyring's own keyring.backends.fail.Keyring.
- The doctor report of the credential source (REQ-T08-02 criterion 4) belongs to the doctor ticket, as TICKET.md assumes. Here the source is exposed by CredentialStore.read_token and by `credentials show` only.
- The user manual has no credentials chapter until P9 (docs/manual/index.md). For now, the variables are documented in src/hscaffold/credentials/README.md and printed by `credentials show`.
- This ticket does not check whether the frozen binary of packaging/ can find its keyring backends, which keyring loads through entry points at run time. It is left to the packaging tickets. The freeze tests run only --version and --help, which load no backend.
- The container READMEs (src/hscaffold/README.md, src/hscaffold/models/README.md, tests/README.md) belong to no task, and ticket_tree.py integrate redraws them (TKT-29). src/hscaffold/models/credentials/ gets no README of its own, as models/language_packs/ has none.
- TokenCheck.TOKEN_PREFIXES in modules/setup/tokens stays the only list of known token prefixes. No second copy is added to the models layer.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09) | 8 of 8 |
| 2 | [K01](#k01), [K10](#k10) | 2 of 2 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K12](#k12), [K14](#k14) | 2 of 2 |
| 5 | [K13](#k13), [K15](#k15), [K17](#k17) | 3 of 3 |
| 6 | [K16](#k16) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K02](#k02) Tests of the credential models | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Stand-in keyrings for the credential tests | 🧪 test-writer | none | [K01](#k01), [K11](#k11) |
| 1 | [K04](#k04) Tests of the credential store | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the credential manager | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests of the hscaffold credentials command | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Test that no token leaks at DEBUG, even after a forced failure | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K08](#k08) Acceptance test: harness.yaml refuses a token and accepts a credential or variable name | 🧪 test-writer | none | none |
| 1 | [K09](#k09) Tests of the real keyring round trip and of its CI job | 🧪 test-writer | none | [K11](#k11), [K14](#k14) |
| 2 | [K01](#k01) Add the keyring library to the engine's dependencies | 🐍 implementer | [K03](#k03) | [K11](#k11) |
| 2 | [K10](#k10) Credential models: names, sources and the token | 🐍 implementer | [K02](#k02) | [K11](#k11), [K15](#k15) |
| 3 | [K11](#k11) Credential store: environment first, then the keyring, every token masked | 🐍 implementer | [K01](#k01), [K03](#k03), [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12), [K14](#k14), [K15](#k15) |
| 4 | [K12](#k12) CredentialStore prints: set, show masked with its source, remove | 🐍 implementer | [K05](#k05), [K11](#k11) | [K13](#k13), [K15](#k15) |
| 4 | [K14](#k14) CI job: the real keyring round trip on each system | 🐍 implementer | [K09](#k09), [K11](#k11) | [K17](#k17) |
| 5 | [K13](#k13) The hscaffold credentials command and its registration | 🐍 implementer | [K06](#k06), [K07](#k07), [K12](#k12) | [K16](#k16) |
| 5 | [K15](#k15) README and graph of credentials/ | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12) | none |
| 5 | [K17](#k17) README and graph of .github/workflows/ for the keyring job | 📝 doc-writer | [K14](#k14) | none |
| 6 | [K16](#k16) README and graph of commands/ for hscaffold credentials | 📝 doc-writer | [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K02["K02 · 🧪 test-writer<br/>Tests of the credential models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Stand-in keyrings for the credential tests"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the credential store"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the credential manager"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the hscaffold credentials command"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Test that no token leaks at DEBUG, even after a forced failure"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Acceptance test: harness.yaml refuses a token and accepts a credential or variable name"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests of the real keyring round trip and of its CI job"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K01["K01 · 🐍 implementer<br/>Add the keyring library to the engine's dependencies"]:::implementer
    K10["K10 · 🐍 implementer<br/>Credential models: names, sources and the token"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Credential store: environment first, then the keyring, every token masked"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>CredentialStore prints: set, show masked with its source, remove"]:::implementer
    K14["K14 · 🐍 implementer<br/>CI job: the real keyring round trip on each system"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The hscaffold credentials command and its registration"]:::implementer
    K15["K15 · 📝 doc-writer<br/>README and graph of credentials/"]:::doc_writer
    K17["K17 · 📝 doc-writer<br/>README and graph of .github/workflows/ for the keyring job"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>README and graph of commands/ for hscaffold credentials"]:::doc_writer
  end
  K03 --> K01
  K02 --> K10
  K01 --> K11
  K03 --> K11
  K04 --> K11
  K09 --> K11
  K10 --> K11
  K05 --> K12
  K11 --> K12
  K09 --> K14
  K11 --> K14
  K06 --> K13
  K07 --> K13
  K12 --> K13
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K14 --> K17
  K13 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k02"></a>K02: Tests of the credential models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/models/credentials/test_enums.py`
- `tests/models/credentials/tokens/test_token.py`

**Done when:** `uv run pytest --collect-only -q tests/models/credentials` fails only on the import of the not-yet-written `hscaffold.models.credentials` modules, and the files follow tests/conventions (one Test class per file, no __init__.py).

**Brief:**

Write the tests of the credential models, which K10 implements in `src/hscaffold/models/credentials/`. Pin them on the interface of this task.

**Specifications:**
- REQ-T08-01 (credential names `github`, `gitlab`, `bitbucket`, `jira`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02 (variable `HSCAFFOLD_<NAME>_TOKEN`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03 (no token in a message): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-06 (AGENT.md rules): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- Repository layout: docs/specs/03-technical/repository-layout.md

**`tests/models/credentials/test_enums.py`:** one `TestEnums` class. Check that:
- the members and kebab-case values of `CredentialName` and `CredentialSource` are as pinned;
- each enum is `@unique`.

**`tests/models/credentials/tokens/test_token.py`:** one `TestCredentialToken` class.
- Write the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.
  - The model has no default, so `test_defaults` and `test_none_becomes_the_default` check that each required field is refused when missing or `None`, with its own exception.
  - `test_round_trip` checks `CredentialToken.model_validate(token.model_dump()) == token`.
- Add tests that:
  - `variable_of(CredentialName.GITHUB) == "HSCAFFOLD_GITHUB_TOKEN"`, the same for each name, through `pytest.mark.parametrize`;
  - `variable` matches `variable_of(name)`;
  - `masked` is `CredentialToken.MASK` and holds no character of the token;
  - `secret()` gives the token back;
  - `str()` and `repr()` of the model never hold the token;
  - the value is stripped, and an empty or whitespace-only value raises `SECredentialTokenInvalidValue`, whose message never holds the value;
  - a bool, a number or an unknown text for `name` or `source` raises its own exception;
  - every exception is an `SEInvalidModelException` with `ExitCode.USAGE`.

Use a fake token such as `"ghp_" + "a1" * 18`, never a real one. Follow the Tests section of AGENT.md: no `__init__.py`, test names as sentences, `pytest.raises` with the specific exception, no `unittest.mock`.

Check that the files load: `uv run pytest --collect-only -q tests/models/credentials`. The only expected failure is the import of `hscaffold.models.credentials`, which is not written yet: report it.

Interface (the tests and the code meet on it): Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.

1. hscaffold.models.credentials.enums
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)
   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"
   VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"
   MASK: ClassVar[str] = "********"
   name: CredentialName = Field(description=...)   # required. validate_name (mode="before"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName
   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource
   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue
   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace("-", "_") + VARIABLE_SUFFIX, e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)
   @property def masked(self) -> str   # always MASK: no character of the token is shown
   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only
   str() and repr() of a CredentialToken never show the token (SecretStr).

### <a id="k03"></a>K03: Stand-in keyrings for the credential tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K01](#k01), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/credentials/keyrings/stand_in_keyring.py`
- `tests/credentials/keyrings/refusing_keyring.py`

**Done when:** `uv run python -c "import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()"` fails only on the import of `keyring`, which K01 adds, and `uv run ruff check tests/credentials/keyrings` is clean.

**Brief:**

Write the two stand-in keyrings that the tests of the credential store, the manager, the command and the leak test use in place of the operating system's keyring. REQ-T08-01 says the default suite uses a stand-in keyring, and REQ-T08-02 tests the variable "with a stand-in keyring that fails on any call".

AGENT.md forbids `unittest.mock`: these are real implementations of keyring's own backend interface, `keyring.backend.KeyringBackend`. The `keyring` library is added to the lock by K01, which runs after this task: write against the pinned interface, and expect `import keyring` to fail until then.

**Specifications:**
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md

**Files:** one helper class per file (AGENT.md, Tests: "A helper class, such as a stand-in server, gets its own file"):
- `tests/credentials/keyrings/stand_in_keyring.py`: `StandInKeyring`, an in-memory keyring.
- `tests/credentials/keyrings/refusing_keyring.py`: `RefusingKeyring`, which fails the test on any call.

Give them the exact signatures of the interface. Make `priority` acceptable to keyring and to mypy: a class attribute, or keyring's `properties.classproperty` as keyring's own backends do. No `__init__.py`. Annotate every signature, and use `Optional`, `Dict`, `List` and `Tuple` from `typing`.

Write no test class in these files: they are helpers, and their behaviour is exercised by K04 to K07. Check that they load with `uv run python -c "import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()"`. Before K01 adds keyring, the only expected failure is `ModuleNotFoundError: No module named 'keyring'`: report it.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k04"></a>K04: Tests of the credential store

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/credentials/test_store.py`

**Done when:** `uv run pytest --collect-only -q tests/credentials/test_store.py` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.

**Brief:**

Write `TestCredentialStore` in `tests/credentials/test_store.py`, the tests of `hscaffold.credentials.store.CredentialStore` and its errors, which K11 implements. Pin them on the interface of this task. Use the stand-in keyrings `StandInKeyring` and `RefusingKeyring`, which K03 writes in the same wave at the paths the interface pins (import them by those paths), and keyring's own `keyring.backends.fail.Keyring`. Pass the environment as a plain dict: never touch `os.environ` or the real keyring.

**Specifications:**
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md

**Behaviours to cover** (ticket acceptance criteria 1, 2, 4 and 5):
- **Round trip:** `save_token` then `read_token` gives the same `secret()` and source `KEYRING`. The entry sits under service `"hscaffold"` and username `name.value`. A token pasted with surrounding spaces is stored stripped.
- **The variable wins (AC2):** with `HSCAFFOLD_GITHUB_TOKEN` set and a `RefusingKeyring`, `read_token` gives the variable's value with source `ENVIRONMENT`, and `RefusingKeyring.calls` stays empty.
- **Both set:** with the variable set and a `StandInKeyring` that holds another value, the variable is read and `calls` stays empty.
- **An empty variable:** with the variable empty or whitespace-only, the keyring value is read, and a WARNING record names the variable (caplog).
- **Missing (AC5):** neither variable nor entry raises `SECredentialMissingError`. Its message holds the credential name, `hscaffold credentials set github` and `HSCAFFOLD_GITHUB_TOKEN`.
- **No Secret Service (AC5):** with `keyring.backends.fail.Keyring()` and no variable, `read_token` and `save_token` raise `SECredentialKeyringError`, whose message names the credential, the command and the variable. The token is never in the message, and no file is written under `tmp_path`. Run the test with `monkeypatch.chdir(tmp_path)` and compare the tree before and after.
- **A failing keyring:** `StandInKeyring(failing=True)` raises `SECredentialKeyringError` for read, save and delete.
- **An empty token:** `save_token` with `""` or `"  "` raises `SECredentialEmptyError`, whose exit code is `ExitCode.USAGE`, and the keyring's `calls` stays empty.
- **Removing twice (AC4):** `delete_token` returns True, then False the second time, with no error.
- **Masks (REQ-T08-03):** with `masks=[mask]`, after `read_token` (either source) and after `save_token`, `mask.mask(text_holding_the_token)` no longer holds the token.
- **Default masks:** with `masks=None`, a store finds the `SecretMask` filter of a handler added to `logging.getLogger("hscaffold")`. Add the handler in the test and remove it in a fixture's teardown.
- **No leak in the logs:** at DEBUG (caplog), no record of any of these runs holds the token.

Use fake tokens built at run time (`"ghp_" + "a1" * 18`). Use `pytest.mark.parametrize` for cases of one behaviour. Name tests as sentences. Assert the specific exception. No `unittest.mock`. No `__init__.py`.

Check that the file loads: `uv run pytest --collect-only -q tests/credentials/test_store.py`. The only expected failures are the imports of the pinned, not-yet-written modules: `hscaffold.credentials...`, `hscaffold.models.credentials...`, `keyring` (added by K01) and the K03 helpers. Report them.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k05"></a>K05: Tests of the credential manager

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/credentials/test_manager.py`

**Done when:** `uv run pytest --collect-only -q tests/credentials/test_manager.py` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.

**Brief:**

Write `TestCredentialManager` in `tests/credentials/test_manager.py`, the tests of `hscaffold.credentials.manager.CredentialManager`, which K12 implements. Pin them on the interface of this task.

Build the manager with a real `CredentialStore(environment={...}, backend=StandInKeyring())` or `RefusingKeyring()` (the K03 helpers, written in the same wave at the paths the interface pins) and a real `TerminalConsole` that writes to a buffer. Read how the existing tests do that, e.g. `tests/setup/replays/test_replay.py`, and `hscaffold.terminal.modes.mode.ModeProbe` and `hscaffold.terminal.consoles.console.TerminalConsole`. Prefer plain mode, so the text is easy to search. No `unittest.mock`.

**Specifications:**
- REQ-T08-01 (show prints the token masked and its source, never in full; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02 (the variable of each credential is listed by `credentials show`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md

**Behaviours to cover** (ticket acceptance criteria 1, 3 and 4):
- `set_token` stores the token in the stand-in keyring under service `hscaffold`, and the output holds `STORED` for the name but never the token.
- `show_token` after a set prints `CredentialToken.MASK`, the source `keyring` and the variable `HSCAFFOLD_GITHUB_TOKEN`, and never the token.
- `show_token` with the variable set and a `RefusingKeyring` prints the source `environment`, and the keyring is not called.
- `remove_token` twice prints `REMOVED`, then `NOTHING_TO_REMOVE`, and neither run raises.
- `show_token` of a credential that is neither stored nor in the environment raises `SECredentialMissingError` unchanged.
- `set_token` with an empty token raises `SECredentialEmptyError`.
- At DEBUG (caplog), no record holds the token.

Use fake tokens built at run time. Name tests as sentences. No `__init__.py`.

Check that the file loads: `uv run pytest --collect-only -q tests/credentials/test_manager.py`. The only expected failures are the imports of the pinned, not-yet-written modules: `hscaffold.credentials`, `hscaffold.models.credentials`, `keyring` (added by K01) and the K03 helpers. Report them.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k06"></a>K06: Tests of the hscaffold credentials command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/commands/credentials/test_credentials.py`

**Done when:** `uv run pytest --collect-only -q tests/commands/credentials` fails only on the import of the pinned, not-yet-written `hscaffold.commands.credentials`, `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.

**Brief:**

Write `TestCredentialsCommand` in `tests/commands/credentials/test_credentials.py`, the tests of `hscaffold.commands.credentials.credentials.CredentialsCommand` and of its registration in `HscaffoldCommand.application()`, which K13 implements. Pin them on the interface of this task.

`tests/commands/` already holds 5 test files, so this test goes in the sub-folder `tests/commands/credentials/`, which mirrors `src/hscaffold/commands/credentials/`.

**Specifications:**
- REQ-T08-01 (set asks with no echo and stores under service `hscaffold`; show is masked with its source; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T01-06 (a command class holds no logic): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md

**How to drive it:**
- Build a `typer.Typer()` with a root callback, as `tests/commands/test_hscaffold.py` and `test_lifecycle.py` do.
- Register `CredentialsCommand(store=CredentialStore(environment={...}, backend=StandInKeyring()))` on it (the K03 helpers, written in the same wave at the paths the interface pins), and run it with `typer.testing.CliRunner`.
- Give the hidden prompt its token through `input=`.

**Behaviours to cover** (ticket acceptance criteria 1, 3 and 4):
- **Set:** `credentials set github` with `input=token + "\n"` exits 0. The stand-in keyring holds the token under `("hscaffold", "github")`, and `result.output` never holds the token (no echo).
- **Show:** after set, `credentials show github` exits 0, and its output holds `********`, `keyring` and `HSCAFFOLD_GITHUB_TOKEN`, but not the token. With the variable in the store's environment and a `RefusingKeyring`, it prints `environment`.
- **Remove twice:** `credentials remove github` twice exits 0 both times. The entry is gone after the first run, and the second prints that there is nothing to remove.
- **Unknown name:** `credentials set nosuch` exits 2 (Typer's usage error).
- **Missing:** `credentials show github` with nothing stored and no variable ends on `SECredentialMissingError`: `result.exception`, or exit code 1 when run under `ErrorReport.guard`.
- **Registration:** `HscaffoldCommand().application()` has a registered group named `credentials` (`registered_groups`).

Use fake tokens built at run time. Name tests as sentences. No `unittest.mock`. No `__init__.py`.

Check that the file loads: `uv run pytest --collect-only -q tests/commands/credentials`. The only expected failures are the imports of the pinned, not-yet-written modules, of `keyring` (added by K01) and of the K03 helpers: report them.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k07"></a>K07: Test that no token leaks at DEBUG, even after a forced failure

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/credentials/leaks/test_token_leaks.py`

**Done when:** `uv run pytest --collect-only -q tests/credentials/leaks` fails only on the import of the pinned, not-yet-written `hscaffold.commands.credentials`, `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.

**Brief:**

Write `TestTokenLeaks` in `tests/credentials/leaks/test_token_leaks.py`, the test of ticket acceptance criterion 6.

The test logs at DEBUG with a known token, including after a forced failure. It then searches the standard output, the standard error, the log records and the written files: no line may hold the token. Pin it on the interface of this task. K13 makes it pass, once the store (K11), the manager (K12) and the command are in place.

**Specifications:**
- REQ-T08-03 (criteria 2, 3 and 6, and its Tests section): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- REQ-T08-02 (criterion 6): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- NFR-SEC-01 and NFR-SEC-02 (secrets found in the output, the logs and the files of a DEBUG run: 0): docs/specs/05-non-functional/security.md

**How to drive it:** run the real engine wiring in-process.
1. Create a `SecretMask` and call `LogSetup(environment={"HSCAFFOLD_LOG_LEVEL": "DEBUG"}, mask=mask).configure()`, as `HscaffoldCommand.main` does. In a fixture's teardown, remove the handler it adds to the `hscaffold` logger and restore the level.
2. Install a `StandInKeyring` (the K03 helper, written in the same wave at the path the interface pins) as the process keyring with keyring's own `keyring.set_keyring(...)`. Restore the previous one with `keyring.set_keyring(previous)` in teardown.
3. Run `HscaffoldCommand().application()` through `typer.testing.CliRunner`, or through `ErrorReport(mask).guard(...)`: read `hscaffold.terminal.error_report` to see how `guard` takes its arguments.
4. Run with `monkeypatch.chdir(tmp_path)`.
5. Capture stdout and stderr with `capfd` or `capsys` and the CliRunner result, and the records with `caplog` at DEBUG.

**Scenarios:**
- `credentials set github` with the token as hidden input, then `credentials show github`, then `credentials remove github`.
- With `HSCAFFOLD_GITHUB_TOKEN` set to the token (`monkeypatch.setenv`): `credentials show github`.
- **Forced failures:**
  - `set` against `StandInKeyring(failing=True)`;
  - `show` with the variable set to the empty string and a failing keyring;
  - `show` against `keyring.backends.fail.Keyring()`, as on a Linux machine with no Secret Service.

For each scenario, assert that the token is in none of these: stdout, stderr, the CliRunner output, the text of each caplog record (`getMessage()`, `exc_text`), the message of any exception raised, and the bytes of every file under `tmp_path`. Use a token of at least 36 characters built at run time.

Name tests as sentences. Use `pytest.mark.parametrize` across scenarios where it reads well. No `unittest.mock`. No `__init__.py`.

Check that the file loads: `uv run pytest --collect-only -q tests/credentials/leaks`. The only expected failures are the imports of the pinned, not-yet-written modules, of `keyring` (added by K01) and of the K03 helpers: report them.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k08"></a>K08: Acceptance test: harness.yaml refuses a token and accepts a credential or variable name

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | none |

**Files** (only this task may change them in its wave):

- `tests/credentials/harness_files/test_tokens.py`

**Done when:** `uv run pytest tests/credentials/harness_files -n 2` passes against the existing code, with no change to `src/`.

**Brief:**

Write `TestHarnessFileTokens` in `tests/credentials/harness_files/test_tokens.py`, the acceptance test of ticket acceptance criterion 7.

Given a `harness.yaml` with a field that holds a token, loading it refuses it, naming the field and never the value. A credential name or a variable name is accepted.

The code that does this already exists:
- `HarnessSection.validate_keys` refuses a key that names a credential with `SEHarnessConfigCredential` (T0.06).
- `CredentialScan.scan_config` refuses a value that looks like a token (known host prefixes, `TokenCheck`) with `SESetupReplayCredentialError` when `hscaffold init --config` replays a file (T2.08).

This ticket proves them against REQ-T08-03 and BR-F1-06, without changing them. **Do not change any file of `src/`.** If a test fails on the existing code, report it in `blocked_by` with the failing assertion, rather than working around it.

**Specifications:**
- BR-F1-06: docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md
- REQ-T08-03 (criterion 1): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md

**Tests:**
- A valid `harness.yaml` written to `tmp_path`, with a `git.token: <token>` key, is refused by `HarnessConfigFile().load(path)` with `SEHarnessConfigCredential`. The message names `git.token`, never the token, and the exit code is `ExitCode.USAGE`. No caplog record at DEBUG holds the token.
- A valid configuration whose `project.description` holds a token with a known prefix (`ghp_`, `glpat-`, `github_pat_`, parametrised) loads. `CredentialScan().scan_config(config)` then refuses it with `SESetupReplayCredentialError`, naming `project.description` and never the token.
- A `project.description` of `github` (a credential name) or `HSCAFFOLD_GITHUB_TOKEN` (a variable name) is accepted by both `load` and `scan_config`.
- `HarnessSection.is_credential("github-key")` is False (a key ending `-key` names a keyring entry), and `HarnessSection.is_credential("token")` is True.

To write a valid `harness.yaml`, read `tests/config/test_harness_config_file.py` and `tests/setup/replays/test_replay.py`, and reuse their shape: build the text in the test or in a fixture of this file. Use fake tokens built at run time. Name tests as sentences. No `unittest.mock`. No `__init__.py`.

Interface (the tests and the code meet on it): Existing code only. Nothing new is implemented for this test (T0.06, T2.06, T2.08):
- hscaffold.config.harness_config_file.HarnessConfigFile(logger: Optional[Logger] = None)
    def load(self, path: Path) -> HarnessConfig   # raises the SEInvalidHarnessConfigException subclass the model raised, its cause prefixed with the path
    def validate(self, data: JsonValue) -> HarnessConfig
- hscaffold.models.config.harness_section.HarnessSection(BaseModel)
    KEYRING_SUFFIX: ClassVar[str] = "-key"; CREDENTIAL_WORDS: ClassVar[Tuple[str, ...]]
    @staticmethod def is_credential(key: str) -> bool
- hscaffold.models.config.harness_config.exceptions.SEHarnessConfigCredential(SEInvalidHarnessConfigException)   # ExitCode.USAGE
- hscaffold.models.config.harness_config.harness_config.HarnessConfig(HarnessSection)
- hscaffold.modules.setup.credential_scans.credential_scan.CredentialScan(tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None)
    def find_credential(self, config: HarnessConfig) -> Optional[str]
    def scan_config(self, config: HarnessConfig) -> None   # raises SESetupReplayCredentialError, from hscaffold.modules.setup.replays.exceptions
- hscaffold.modules.setup.tokens.token_check.TokenCheck(logger: Optional[Logger] = None)
    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]]; TOKEN_CHARS_MIN: ClassVar[int] = 32
    def looks_like_token(self, value: str) -> bool
- hscaffold.exceptions.enums.ExitCode (USAGE, FAILURE)

### <a id="k09"></a>K09: Tests of the real keyring round trip and of its CI job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/credentials/real_keyrings/test_real_keyring.py`
- `tests/credentials/real_keyrings/test_keyring_job.py`

**Done when:** `uv run pytest --collect-only -q tests/credentials/real_keyrings` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, or of `keyring`.

**Brief:**

Write two test files for the round trip through the operating system's real keyring on Windows, macOS and Linux in CI (ticket acceptance criterion 1; REQ-T08-01, Measure: "Round trip (set, read, remove) passed on the three systems in CI: 3 of 3"). The `keyring` library is added by K01 after this wave: write against the pinned interface.

**Specifications:**
- REQ-T08-01 (Tests: "A test stores, reads and removes a token through the real keyring of each CI system (Windows, macOS, and Linux with a Secret Service)"): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- Platforms budget (3 systems of the CI matrix): docs/specs/05-non-functional/platforms.md

**1. `tests/credentials/real_keyrings/test_real_keyring.py`:** one `TestRealKeyring` class, decorated with `pytest.mark.skipif(os.environ.get("HSCAFFOLD_REAL_KEYRING") != "1", reason=...)`, so that the default suite never touches the machine's keyring. Use `CredentialStore(environment={})` with its default backend, the real `keyring.get_keyring()`.
- `save_token(CredentialName.GITHUB, token)`, then `read_token` gives the same `secret()` with source `KEYRING`.
- `delete_token` returns True, a second `delete_token` returns False, and `read_token` then raises `SECredentialMissingError`.
- Clean up in a fixture's teardown, so the entry never survives a failure.

Use a random token built at run time (`secrets.token_hex`).

**2. `tests/credentials/real_keyrings/test_keyring_job.py`:** one `TestKeyringJob` class that reads `.github/workflows/ci.yml` with `yaml.safe_load` and checks the job `keyring` that K14 adds. Read `tests/packaging/freeze/test_job.py` and `tests/ci/workflows/helpers.py` for how the existing job tests read the workflow. Check that the job:
- `needs: scope`, with `if: needs.scope.outputs.code == 'true'`;
- has `timeout-minutes`;
- uses `strategy.matrix.os: ${{ fromJSON(needs.scope.outputs.systems) }}` with `fail-fast: false`;
- runs on `${{ matrix.os }}`;
- sets `HSCAFFOLD_REAL_KEYRING: "1"`;
- has a step that runs `pytest tests/credentials/real_keyrings`;
- has a Linux-only step (`if: runner.os == 'Linux'`) that installs `gnome-keyring` and runs the tests inside `dbus-run-session` after unlocking `gnome-keyring-daemon`.

Name tests as sentences. No `unittest.mock`. No `__init__.py`.

Check that the files load: `uv run pytest --collect-only -q tests/credentials/real_keyrings`. The only expected failures are the imports of the pinned, not-yet-written modules and of `keyring` (added by K01): report them.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k01"></a>K01: Add the keyring library to the engine's dependencies

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `pyproject.toml`
- `uv.lock`

**Done when:** `uv sync --locked` succeeds, `uv run python -c "import keyring.backend, keyring.errors, keyring.backends.fail"` exits 0, and `uv run python -c "import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()"` exits 0.

**Brief:**

Add the `keyring` library to the engine's runtime dependencies, as D19 says the keyring library is a dependency of the engine. The stand-in keyrings of K03 (`tests/credentials/keyrings/`), written in wave 1, subclass `keyring.backend.KeyringBackend`: they are the tests this task makes load.

**Specifications:**
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- Repository layout: docs/specs/03-technical/repository-layout.md

**What to do:**
1. In `pyproject.toml`, add `"keyring>=25"` to `[project] dependencies`, beside `typer`, `pydantic`, `pyyaml` and `rich`. The engine supports Python 3.11 and later, and keyring 25 supports 3.11.
2. Run `uv lock` so that `uv.lock` holds keyring and its per-system dependencies (pywin32-ctypes on Windows, SecretStorage and jeepney on Linux, jaraco.*). Change nothing else in the lock.
3. Run `uv run mypy src tests --exclude "^tests/(harness|ci)/"`. If mypy reports missing stubs for `keyring`, add a `[[tool.mypy.overrides]]` entry with `module = ["keyring", "keyring.*"]` and `ignore_missing_imports = true`. If it reports nothing about keyring, add nothing.

The two files are one unit (LV-P0-02): no other task touches them. Write no Python code.

### <a id="k10"></a>K10: Credential models: names, sources and the token

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/credentials/__init__.py`
- `src/hscaffold/models/credentials/enums.py`
- `src/hscaffold/models/credentials/tokens/__init__.py`
- `src/hscaffold/models/credentials/tokens/token.py`
- `src/hscaffold/models/credentials/tokens/exceptions/__init__.py`
- `src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py`

**Done when:** `uv run pytest tests/models/credentials -n 2` passes, `uv run mypy src/hscaffold/models/credentials` reports no error, `uv run ruff check src/hscaffold/models/credentials` is clean, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement the Pydantic models of the credential in `src/hscaffold/models/credentials/`, exactly as the interface of this task pins them, so that K02's tests pass.

**Specifications:**
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D37 (models layer, no classmethod): docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md
- REQ-T01-06 (AGENT.md): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- Repository layout: docs/specs/03-technical/repository-layout.md

**Rules (AGENT.md, the Harness-Scaffold section first):**
- **Imports and logging:** `models/` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.
- **One class per file:**
  - the enums share `models/credentials/enums.py`, sorted by name, each `@unique`, with its members listed under `Attributes:`;
  - the model exceptions share `tokens/exceptions/credential_token_exceptions.py`, with the base `SEInvalidCredentialTokenException` first, then the others sorted by name;
  - `tokens/exceptions/__init__.py` re-exports them in a sorted `__all__`.
- **Entity folder:** the files of `tokens/` start with `token`, so the model file is `tokens/token.py`.
- **Fields and validators:** every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode="before")` with no `@classmethod` (ruff is configured for it). Each validator raises its own exception and rejects `bool` and other types. `value` is a `SecretStr`, stripped, never empty.
- **Messages never quote the token:**
  - the value error's cause is "Invalid value: an empty token." or "Invalid value: a &lt;type> where a token is expected.", with no `{value!r}`;
  - the name and source errors may quote what was given, as in `Invalid name: {value!r}.`;
  - each message has one sentence per line, the first line ending with `# noqa: E501` when there are two.
- **Model config and methods:** `model_config = ConfigDict(extra="forbid", frozen=True)`. `variable_of` is a `@staticmethod`. `variable` and `masked` are `@property` under the Publicly Exposed Methods banner.
- **Docstrings:** Google style on every class and method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`.
- **Imports:** `from __future__ import annotations` first. Imports in their commented groups. `Optional`, `List` and `Union` from `typing`, never `|`.
- **Prose:** British English and no em dash.

`src/hscaffold/models/README.md` is a container README: do not edit it, as `ticket_tree.py integrate` redraws it.

Interface (the tests and the code meet on it): Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.

1. hscaffold.models.credentials.enums
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)
   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"
   VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"
   MASK: ClassVar[str] = "********"
   name: CredentialName = Field(description=...)   # required. validate_name (mode="before"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName
   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource
   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue
   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace("-", "_") + VARIABLE_SUFFIX, e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)
   @property def masked(self) -> str   # always MASK: no character of the token is shown
   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only
   str() and repr() of a CredentialToken never show the token (SecretStr).

### <a id="k11"></a>K11: Credential store: environment first, then the keyring, every token masked

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K03](#k03), [K04](#k04), [K09](#k09), [K10](#k10) | [K12](#k12), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/credentials/store.py`
- `src/hscaffold/credentials/exceptions/__init__.py`
- `src/hscaffold/credentials/exceptions/credential_errors.py`

**Done when:** `uv run pytest tests/credentials/test_store.py tests/credentials/real_keyrings -n 2` passes (the real-keyring test skipped), `uv run mypy src/hscaffold/credentials` reports no error, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `CredentialStore` and the `SECredentialError` family in `src/hscaffold/credentials/`, exactly as the interface of this task pins them, so that K04's tests pass. K09's real-keyring test also passes on a machine with a keyring and `HSCAFFOLD_REAL_KEYRING=1`.

**Specifications:**
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-03 (remove twice does nothing): docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- T8 Credentials and safety: docs/specs/03-technical/t08-credentials-and-safety/README.md
- Repository layout (`credentials/` holds the keyring and the environment variables): docs/specs/03-technical/repository-layout.md

**Rules (AGENT.md, the Harness-Scaffold section first):**
- **Error family:**
  - `exceptions/credential_errors.py` holds `SECredentialError(SEError)` first, then its subclasses sorted by name. `SECredentialEmptyError` sets `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`.
  - `exceptions/__init__.py` re-exports them in a sorted `__all__`.
  - Callers import from `hscaffold.credentials.exceptions`.
- **Messages:**
  - Each error's cause and action name the credential, `hscaffold credentials set <name>` and the variable `HSCAFFOLD_<NAME>_TOKEN`, and never the token. Example cause: "No github token in HSCAFFOLD_GITHUB_TOKEN nor in the keyring." Example action: "Run hscaffold credentials set github, or set HSCAFFOLD_GITHUB_TOKEN."
  - For a keyring that is unavailable, the cause says the keyring cannot be used, and logs and messages quote only `type(error).__name__`.
  - Use the `exception-and-log-messages` skill: one sentence per line, and `# noqa: E501` on the first line.
- **Logging:**
  - The store takes its logger last, `self.logger = logger if logger else getLogger(__name__)`.
  - It logs DEBUG for each decision, INFO for what was read, stored or removed (name, source and variable only), WARNING for an empty variable (naming it), and ERROR just before each raise.
  - **Never log a value**, lazy arguments only, and `raise ... from error`.
- **Keyring:**
  - `from keyring.backend import KeyringBackend`, and `keyring.errors.KeyringError` and `PasswordDeleteError`.
  - Catch `PasswordDeleteError` before `KeyringError`.
  - Resolve `keyring.get_keyring()` lazily, in a private helper, only when the keyring is first needed. Never resolve it when the variable is used.
  - Never write a token to a file.
- **Masks:** a private helper gives the masks. It returns the given ones, or, when none were given, the `SecretMask` instances among `handler.filters` of every handler of `logging.getLogger(LogSetup.LOGGER_NAME)`. Register each value read or stored with every mask.
- **Class layout:** constants (`SERVICE`, `SET_COMMAND`) as `ClassVar`s above the constructor, then the Internal Helpers banner (names starting with `_`), then the Publicly Exposed banner. Sync methods only.
- **Docstrings:** Google style on every class and method, private ones included, with `Raises:` on each method that raises.
- **Typing:** `Optional`, `Mapping` and `Sequence` from `typing`. No `Any`, no `object`, no `|`. `from __future__ import annotations` first, and imports in their commented groups.
- **Prose:** British English and no em dash.

Leave `src/hscaffold/credentials/__init__.py` empty as it is. Do not touch `README.md`: K15 rewrites it.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k12"></a>K12: CredentialStore prints: set, show masked with its source, remove

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K11](#k11) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/credentials/store.py`
- `tests/credentials/test_store.py`
- `tests/credentials/test_manager.py`

**Done when:** `uv run pytest tests/commands tests/credentials -n 2` passes (the real-keyring test skipped), `uv run mypy src tests --exclude "^tests/(harness|ci)/"` reports no error, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Fold the printing into `CredentialStore` in `src/hscaffold/credentials/store.py`, as one class per entity (AGENT.md, the plan change approved after the first run stopped on `one-class-per-entity`). **Never write `src/hscaffold/credentials/manager.py`, nor a `CredentialManager` class.** `CredentialStore` is the class the `hscaffold credentials` command calls: it drives the keyring and prints one line per action through the terminal kit (`TerminalConsole.line` with a `LineKind`).

**1. `src/hscaffold/credentials/store.py`:** add the `STORED`, `SHOWN`, `REMOVED` and `NOTHING_TO_REMOVE` texts, the `console` argument (before the logger, `TerminalConsole()` when `None`) and `set_token`, `show_token` and `remove_token`, exactly as the interface of this task pins them. Change none of the existing behaviour of `read_token`, `save_token` and `delete_token`.

**2. The tests of `tests/credentials/test_manager.py`** (K05's, integrated): move each into the `TestCredentialStore` class of `tests/credentials/test_store.py`, building `CredentialStore(..., console=console)` where they built `CredentialManager(store=store, console=console)`, and `CredentialStore.STORED` and so on where they read `CredentialManager.STORED`. Keep every assertion and every test name, merge the fixtures without duplicating one, then delete `tests/credentials/test_manager.py`.

**Specifications:**
- REQ-T08-01 (show prints the token masked and its source, never in full; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02 (the variable is listed by `credentials show`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md

**Rules (AGENT.md):**
- **Construction and logging:** build the default `TerminalConsole()` in the constructor when `None`, never passing a logger. The logger is the last argument and is stored by the class itself. Log DEBUG before and INFO after each action, with the name and the source only, **never the token**. Lazy arguments.
- **Layout:** the texts are `ClassVar`s above the constructor. Public methods go under the Publicly Exposed banner. Sync only.
- **Errors:** let the store's errors propagate. `ErrorReport.guard` reports them, masked.
- **Style:** Google docstrings everywhere. `from __future__ import annotations` first. Imports in their commented groups. British English, no em dash.

Do not touch `README.md`: K15 rewrites it.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k14"></a>K14: CI job: the real keyring round trip on each system

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K11](#k11) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `.github/workflows/ci.yml`

**Done when:** `uv run pytest tests/credentials/real_keyrings/test_keyring_job.py tests/ci/workflows -n 2` passes, and `.github/workflows/ci.yml` parses with `yaml.safe_load`.

**Brief:**

Add a `keyring` job to `.github/workflows/ci.yml` that runs `tests/credentials/real_keyrings` against the real keyring of each system: Keychain on macOS, Credential Manager on Windows, and Secret Service on Linux. The job must pass K09's `tests/credentials/real_keyrings/test_keyring_job.py`, and the existing `tests/ci/workflows/test_ci_workflow.py`, which wants every job to need `scope` and to have a `timeout-minutes`.

**Specifications:**
- REQ-T08-01 (Measure: round trip passed on the three systems in CI, 3 of 3; Tests: the real keyring of each CI system, Linux with a Secret Service): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- Platforms budget: docs/specs/05-non-functional/platforms.md

**The job,** modelled on the `freeze` job:
- `name: Keyring · ${{ matrix.os }}`, `needs: scope`, `if: needs.scope.outputs.code == 'true'`.
- `runs-on: ${{ matrix.os }}`, `timeout-minutes: 15`.
- `strategy: {fail-fast: false, matrix: {os: ${{ fromJSON(needs.scope.outputs.systems) }}}}`.
- Job-level `env: HSCAFFOLD_REAL_KEYRING: "1"`.
- **Steps:**
  1. `actions/checkout@v5`.
  2. `astral-sh/setup-uv@v6` with Python "3.11" and its cache.
  3. `uv sync --locked`.
  4. A Linux-only install step, `if: runner.os == 'Linux'`: `sudo apt-get update && sudo apt-get install -y gnome-keyring dbus-x11`.
  5. A Linux-only test step that runs `dbus-run-session -- bash -c "echo -n 'ci' | gnome-keyring-daemon --unlock --components=secrets && uv run pytest tests/credentials/real_keyrings -p no:xdist"`.
  6. A non-Linux test step, `if: runner.os != 'Linux'`, that runs `uv run pytest tests/credentials/real_keyrings -p no:xdist`.

The main `checks` job runs the whole suite without the variable, so the real-keyring test is skipped there. Add a comment line at the top of the file naming the new job, in the style of the existing header comments. Change nothing else.

### <a id="k13"></a>K13: The hscaffold credentials command and its registration

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K07](#k07), [K12](#k12) | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/credentials/__init__.py`
- `src/hscaffold/commands/credentials/credentials.py`
- `src/hscaffold/commands/hscaffold.py`

**Done when:** `uv run pytest tests/commands tests/credentials -n 2` passes (the real-keyring test skipped), `uv run mypy src tests --exclude "^tests/(harness|ci)/"` reports no error, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Implement `CredentialsCommand` in `src/hscaffold/commands/credentials/credentials.py`, and register it in `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`), exactly as the interface of this task pins them, so that K06's and K07's tests pass.

`src/hscaffold/commands/` already holds 5 Python files, the limit. The command therefore goes in the sub-folder `commands/credentials/`, with an empty `__init__.py`, as `commands/init/init.py` does.

**Specifications:**
- REQ-T08-01 (`hscaffold credentials set` asks with no echo; show is masked with its source; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T01-06 (a command class holds no logic): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md
- Repository layout (`commands/` holds no logic): docs/specs/03-technical/repository-layout.md

**Rules (AGENT.md, the Harness-Scaffold section):**
- **Typer:** Typer is imported only in `commands/`.
- **No logic:** the command class holds no branch, loop, `try`, `with` or comprehension. Its only `if` is the logger default. The constructor keeps `self.store = store or CredentialStore()`, and each method calls `self.store`.
- **The token:** it is read by `typer.prompt(self.TOKEN_QUESTION, hide_input=True)` inside `set_credential`, so it is never echoed and never an option or an argument.
- **The name:** the argument is typed `CredentialName`, so Typer refuses an unknown name with exit code 2.
- **Registration:** `register` builds a sub-application with `no_args_is_help=True` and adds it with `app.add_typer`.
- **Logging:** each method logs DEBUG with the name only. Logger last. Never pass a logger when creating a class.
- **Texts:** `HELP` texts as `ClassVar`s. Write usage and exit codes under `Notes:` in the class docstring, as `InitCommand` does.
- **`hscaffold.py`:** add `CredentialsCommand().register(app)` to `application()`, and the credentials command to its `Returns:` docstring. Change nothing else.
- **Style:** Google docstrings everywhere. `from __future__ import annotations` first. Imports in their commented groups. British English, no em dash.

Do not touch `src/hscaffold/commands/README.md`: K16 updates it.

Interface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.

1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)
   @unique class CredentialName(StrEnum): BITBUCKET = "bitbucket", GITHUB = "github", GITLAB = "gitlab", JIRA = "jira"
   @unique class CredentialSource(StrEnum): ENVIRONMENT = "environment", KEYRING = "keyring"

2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:
   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE
   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)
   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value

3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)
   model_config = ConfigDict(extra="forbid", frozen=True)
   VARIABLE_PREFIX: ClassVar[str] = "HSCAFFOLD_"; VARIABLE_SUFFIX: ClassVar[str] = "_TOKEN"; MASK: ClassVar[str] = "********"
   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty
   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. "HSCAFFOLD_GITHUB_TOKEN"
   @property def variable(self) -> str
   @property def masked(self) -> str   # always MASK
   def secret(self) -> str   # self.value.get_secret_value()

4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:
   class SECredentialError(SEError)   # base, ExitCode.FAILURE
   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set
   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)
   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential
   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. "github"), the command "hscaffold credentials set github" and the variable "HSCAFFOLD_GITHUB_TOKEN", and never holds the token.

5. hscaffold.credentials.store: class CredentialStore
   SERVICE: ClassVar[str] = "hscaffold"   # the keyring service. The keyring username is name.value
   SET_COMMAND: ClassVar[str] = "hscaffold credentials set"
   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
     - environment: os.environ when None.
     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.
     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is "hscaffold". They are looked up at each registration, so a store made before LogSetup.configure() still masks.
   def read_token(self, name: CredentialName) -> CredentialToken
     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.
     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.
     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.
     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.
   def save_token(self, name: CredentialName, token: str) -> None
     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.
     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.
   def delete_token(self, name: CredentialName) -> bool
     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.
     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.
     - Never reads or changes the environment variable.

6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py
   STORED: ClassVar[str] = "Stored the {name} token in the keyring."
   SHOWN: ClassVar[str] = "{name}: {masked}, from the {source}. Variable: {variable}."
   REMOVED: ClassVar[str] = "Removed the {name} token from the keyring."
   NOTHING_TO_REMOVE: ClassVar[str] = "No {name} token in the keyring: nothing to remove."
   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None
   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))
   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))
   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))
   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.

7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension
   NAME: ClassVar[str] = "credentials"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = "Token"
   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch
   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands "set" (set_credential), "show" (show_credential) and "remove" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)
   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token
   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)
   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)
   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.
   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so "hscaffold credentials set|show|remove &lt;name>" works and application.registered_groups holds a group named "credentials".

8. Test helpers (tests only, no __init__.py):
   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring
     priority = 1 (a class attribute, or keyring's classproperty)
     def __init__(self, failing: bool = False) -> None
     entries: Dict[Tuple[str, str], str]   # (service, username) -> password
     calls: List[str]   # names of the methods called, in order
     def get_password(self, service: str, username: str) -> Optional[str]
     def set_password(self, service: str, username: str, password: str) -> None
     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry
     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).
   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.
     priority = 1
     def __init__(self) -> None
     calls: List[str]
     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError("The keyring was called.")

### <a id="k15"></a>K15: README and graph of credentials/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K10](#k10), [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/credentials/README.md`
- `src/hscaffold/credentials/.graphify/graph.svg`
- `src/hscaffold/credentials/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/git/bitbucket/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/git/bitbucket/.graphify/graph.svg`
- `src/hscaffold/adapters/git/github/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/git/github/.graphify/graph.svg`
- `src/hscaffold/adapters/git/gitlab/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/git/gitlab/.graphify/graph.svg`
- `src/hscaffold/adapters/git/plain/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/git/plain/.graphify/graph.svg`
- `src/hscaffold/adapters/pm/github_projects/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/pm/github_projects/.graphify/graph.svg`
- `src/hscaffold/adapters/pm/gitlab/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/pm/gitlab/.graphify/graph.svg`
- `src/hscaffold/adapters/pm/jira/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/adapters/pm/jira/.graphify/graph.svg`
- `src/hscaffold/modules/adoption/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/modules/adoption/.graphify/graph.svg`
- `src/hscaffold/modules/board/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/modules/board/.graphify/graph.svg`
- `src/hscaffold/modules/qa/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/modules/qa/.graphify/graph.svg`
- `src/hscaffold/modules/tickets/.graphify/GRAPH_REPORT.md`
- `src/hscaffold/modules/tickets/.graphify/graph.svg`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/credentials` prints nothing.

**Brief:**

Rewrite `src/hscaffold/credentials/README.md`, today a three-line stub, in the shape of the root README, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/credentials`.

**Specifications to link,** as relative links by their IDs:
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- BR-F1-06: docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md
- T8: docs/specs/03-technical/t08-credentials-and-safety/README.md
- The repository layout: docs/specs/03-technical/repository-layout.md

**What the README says, from the code only:**
- **Credentials:** the four names (`github`, `gitlab`, `bitbucket`, `jira`) and the variable of each (`HSCAFFOLD_GITHUB_TOKEN`...), in a table.
- **Keyring entry:** service `hscaffold`, username the credential name.
- **Read order:** the variable first, when set and not blank, with the keyring never called then. An empty variable gives a warning and the keyring is read. Then the keyring.
- **Masking:** every token read or stored is registered with the `SecretMask` of the log handlers, and no token is written to a file, a log or a message.
- **Errors:** the three errors, with their exit codes and what each names.
- **The printing:** what `CredentialStore` prints for set, show (masked, its source, its variable) and remove (a second run does nothing).
- **The models** in `src/hscaffold/models/credentials/`: `CredentialName`, `CredentialSource` and `CredentialToken`.
- **The tests:** `tests/credentials/`, the stand-in keyrings, and the real-keyring test run only with `HSCAFFOLD_REAL_KEYRING=1` by the `keyring` CI job.
- **A Mermaid diagram:** command, then `CredentialStore`, which prints each action and reads the environment first and then the keyring, with the `SecretMask` beside it.

State the Proposed items as Proposed: the names, the service, the variable pattern and the empty-variable warning. Say that the `doctor` report of the source comes with the doctor ticket.

Do not edit the container READMEs `src/hscaffold/README.md` and `src/hscaffold/models/README.md`: `ticket_tree.py integrate` redraws them. Write plain British English with no em dash.

### <a id="k17"></a>K17: README and graph of .github/workflows/ for the keyring job

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `.github/workflows/README.md`
- `.github/workflows/.graphify/graph.svg`
- `.github/workflows/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.

**Brief:**

Update `.github/workflows/README.md` for the new `keyring` job of `ci.yml`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`.

**Describe the job:**
- it waits for `scope` and runs when the engine's code changed, on the systems the scope gives (Linux on a feature pull request, the three systems at night, at a release and on `full-matrix`);
- it sets `HSCAFFOLD_REAL_KEYRING=1`;
- on Linux, it installs `gnome-keyring` and runs the tests inside `dbus-run-session` with an unlocked Secret Service;
- it runs `pytest tests/credentials/real_keyrings`, the set, read and remove round trip through the real keyring;
- the main `checks` job skips that test.

Add the job to the Mermaid diagram and to the command list of the README, beside `freeze`.

**Specifications to link,** as relative links by their IDs:
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md
- The platforms budget: docs/specs/05-non-functional/platforms.md

Describe only what `ci.yml` does, in plain British English with no em dash.

### <a id="k16"></a>K16: README and graph of commands/ for hscaffold credentials

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/graph.svg`
- `src/hscaffold/commands/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

Update `src/hscaffold/commands/README.md` for the new `hscaffold credentials` command (`commands/credentials/credentials.py`, `CredentialsCommand`, registered by `HscaffoldCommand.application()`), following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.

**Add:**
- the command to the status note, as built by T4.01;
- its usage: `hscaffold credentials set|show|remove <name>`, with the names `github`, `gitlab`, `bitbucket` and `jira`;
- that `set` asks for the token with no echo (a hidden Typer prompt, never an option or an argument), that `show` prints it masked with its source and its variable, and that `remove` does nothing on a second run;
- the exit codes: 0, 1 for a missing credential or an unusable keyring, 2 for an unknown name or an empty token;
- that it holds no logic and calls `CredentialStore` of `src/hscaffold/credentials/`;
- the sub-folder `credentials/` in the structure, with the reason: `commands/` is at five files;
- the tests in `tests/commands/credentials/`;
- the credentials command in the Mermaid diagram.

**Specifications to link,** as relative links by their IDs:
- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md
- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md
- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md
- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md

Write that the command name and its actions are Proposed. Describe only what the code and the specifications say, in plain British English with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K02",
    "title": "Tests of the credential models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/credentials/test_enums.py",
      "tests/models/credentials/tokens/test_token.py"
    ],
    "brief": "Write the tests of the credential models, which K10 implements in `src/hscaffold/models/credentials/`. Pin them on the interface of this task.\n\n**Specifications:**\n- REQ-T08-01 (credential names `github`, `gitlab`, `bitbucket`, `jira`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02 (variable `HSCAFFOLD_<NAME>_TOKEN`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03 (no token in a message): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-06 (AGENT.md rules): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\n**`tests/models/credentials/test_enums.py`:** one `TestEnums` class. Check that:\n- the members and kebab-case values of `CredentialName` and `CredentialSource` are as pinned;\n- each enum is `@unique`.\n\n**`tests/models/credentials/tokens/test_token.py`:** one `TestCredentialToken` class.\n- Write the six model tests of AGENT.md: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`.\n  - The model has no default, so `test_defaults` and `test_none_becomes_the_default` check that each required field is refused when missing or `None`, with its own exception.\n  - `test_round_trip` checks `CredentialToken.model_validate(token.model_dump()) == token`.\n- Add tests that:\n  - `variable_of(CredentialName.GITHUB) == \"HSCAFFOLD_GITHUB_TOKEN\"`, the same for each name, through `pytest.mark.parametrize`;\n  - `variable` matches `variable_of(name)`;\n  - `masked` is `CredentialToken.MASK` and holds no character of the token;\n  - `secret()` gives the token back;\n  - `str()` and `repr()` of the model never hold the token;\n  - the value is stripped, and an empty or whitespace-only value raises `SECredentialTokenInvalidValue`, whose message never holds the value;\n  - a bool, a number or an unknown text for `name` or `source` raises its own exception;\n  - every exception is an `SEInvalidModelException` with `ExitCode.USAGE`.\n\nUse a fake token such as `\"ghp_\" + \"a1\" * 18`, never a real one. Follow the Tests section of AGENT.md: no `__init__.py`, test names as sentences, `pytest.raises` with the specific exception, no `unittest.mock`.\n\nCheck that the files load: `uv run pytest --collect-only -q tests/models/credentials`. The only expected failure is the import of `hscaffold.models.credentials`, which is not written yet: report it.\n\nInterface (the tests and the code meet on it): Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\n1. hscaffold.models.credentials.enums\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)\n   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"\n   VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"\n   MASK: ClassVar[str] = \"********\"\n   name: CredentialName = Field(description=...)   # required. validate_name (mode=\"before\"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName\n   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource\n   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue\n   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace(\"-\", \"_\") + VARIABLE_SUFFIX, e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)\n   @property def masked(self) -> str   # always MASK: no character of the token is shown\n   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only\n   str() and repr() of a CredentialToken never show the token (SecretStr).",
    "done_when": "`uv run pytest --collect-only -q tests/models/credentials` fails only on the import of the not-yet-written `hscaffold.models.credentials` modules, and the files follow tests/conventions (one Test class per file, no __init__.py).",
    "interface": "Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\n1. hscaffold.models.credentials.enums\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)\n   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"\n   VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"\n   MASK: ClassVar[str] = \"********\"\n   name: CredentialName = Field(description=...)   # required. validate_name (mode=\"before\"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName\n   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource\n   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue\n   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace(\"-\", \"_\") + VARIABLE_SUFFIX, e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)\n   @property def masked(self) -> str   # always MASK: no character of the token is shown\n   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only\n   str() and repr() of a CredentialToken never show the token (SecretStr).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Stand-in keyrings for the credential tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/keyrings/stand_in_keyring.py",
      "tests/credentials/keyrings/refusing_keyring.py"
    ],
    "brief": "Write the two stand-in keyrings that the tests of the credential store, the manager, the command and the leak test use in place of the operating system's keyring. REQ-T08-01 says the default suite uses a stand-in keyring, and REQ-T08-02 tests the variable \"with a stand-in keyring that fails on any call\".\n\nAGENT.md forbids `unittest.mock`: these are real implementations of keyring's own backend interface, `keyring.backend.KeyringBackend`. The `keyring` library is added to the lock by K01, which runs after this task: write against the pinned interface, and expect `import keyring` to fail until then.\n\n**Specifications:**\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n\n**Files:** one helper class per file (AGENT.md, Tests: \"A helper class, such as a stand-in server, gets its own file\"):\n- `tests/credentials/keyrings/stand_in_keyring.py`: `StandInKeyring`, an in-memory keyring.\n- `tests/credentials/keyrings/refusing_keyring.py`: `RefusingKeyring`, which fails the test on any call.\n\nGive them the exact signatures of the interface. Make `priority` acceptable to keyring and to mypy: a class attribute, or keyring's `properties.classproperty` as keyring's own backends do. No `__init__.py`. Annotate every signature, and use `Optional`, `Dict`, `List` and `Tuple` from `typing`.\n\nWrite no test class in these files: they are helpers, and their behaviour is exercised by K04 to K07. Check that they load with `uv run python -c \"import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()\"`. Before K01 adds keyring, the only expected failure is `ModuleNotFoundError: No module named 'keyring'`: report it.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run python -c \"import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()\"` fails only on the import of `keyring`, which K01 adds, and `uv run ruff check tests/credentials/keyrings` is clean.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the credential store",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/test_store.py"
    ],
    "brief": "Write `TestCredentialStore` in `tests/credentials/test_store.py`, the tests of `hscaffold.credentials.store.CredentialStore` and its errors, which K11 implements. Pin them on the interface of this task. Use the stand-in keyrings `StandInKeyring` and `RefusingKeyring`, which K03 writes in the same wave at the paths the interface pins (import them by those paths), and keyring's own `keyring.backends.fail.Keyring`. Pass the environment as a plain dict: never touch `os.environ` or the real keyring.\n\n**Specifications:**\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n\n**Behaviours to cover** (ticket acceptance criteria 1, 2, 4 and 5):\n- **Round trip:** `save_token` then `read_token` gives the same `secret()` and source `KEYRING`. The entry sits under service `\"hscaffold\"` and username `name.value`. A token pasted with surrounding spaces is stored stripped.\n- **The variable wins (AC2):** with `HSCAFFOLD_GITHUB_TOKEN` set and a `RefusingKeyring`, `read_token` gives the variable's value with source `ENVIRONMENT`, and `RefusingKeyring.calls` stays empty.\n- **Both set:** with the variable set and a `StandInKeyring` that holds another value, the variable is read and `calls` stays empty.\n- **An empty variable:** with the variable empty or whitespace-only, the keyring value is read, and a WARNING record names the variable (caplog).\n- **Missing (AC5):** neither variable nor entry raises `SECredentialMissingError`. Its message holds the credential name, `hscaffold credentials set github` and `HSCAFFOLD_GITHUB_TOKEN`.\n- **No Secret Service (AC5):** with `keyring.backends.fail.Keyring()` and no variable, `read_token` and `save_token` raise `SECredentialKeyringError`, whose message names the credential, the command and the variable. The token is never in the message, and no file is written under `tmp_path`. Run the test with `monkeypatch.chdir(tmp_path)` and compare the tree before and after.\n- **A failing keyring:** `StandInKeyring(failing=True)` raises `SECredentialKeyringError` for read, save and delete.\n- **An empty token:** `save_token` with `\"\"` or `\"  \"` raises `SECredentialEmptyError`, whose exit code is `ExitCode.USAGE`, and the keyring's `calls` stays empty.\n- **Removing twice (AC4):** `delete_token` returns True, then False the second time, with no error.\n- **Masks (REQ-T08-03):** with `masks=[mask]`, after `read_token` (either source) and after `save_token`, `mask.mask(text_holding_the_token)` no longer holds the token.\n- **Default masks:** with `masks=None`, a store finds the `SecretMask` filter of a handler added to `logging.getLogger(\"hscaffold\")`. Add the handler in the test and remove it in a fixture's teardown.\n- **No leak in the logs:** at DEBUG (caplog), no record of any of these runs holds the token.\n\nUse fake tokens built at run time (`\"ghp_\" + \"a1\" * 18`). Use `pytest.mark.parametrize` for cases of one behaviour. Name tests as sentences. Assert the specific exception. No `unittest.mock`. No `__init__.py`.\n\nCheck that the file loads: `uv run pytest --collect-only -q tests/credentials/test_store.py`. The only expected failures are the imports of the pinned, not-yet-written modules: `hscaffold.credentials...`, `hscaffold.models.credentials...`, `keyring` (added by K01) and the K03 helpers. Report them.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest --collect-only -q tests/credentials/test_store.py` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the credential manager",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/test_manager.py"
    ],
    "brief": "Write `TestCredentialManager` in `tests/credentials/test_manager.py`, the tests of `hscaffold.credentials.manager.CredentialManager`, which K12 implements. Pin them on the interface of this task.\n\nBuild the manager with a real `CredentialStore(environment={...}, backend=StandInKeyring())` or `RefusingKeyring()` (the K03 helpers, written in the same wave at the paths the interface pins) and a real `TerminalConsole` that writes to a buffer. Read how the existing tests do that, e.g. `tests/setup/replays/test_replay.py`, and `hscaffold.terminal.modes.mode.ModeProbe` and `hscaffold.terminal.consoles.console.TerminalConsole`. Prefer plain mode, so the text is easy to search. No `unittest.mock`.\n\n**Specifications:**\n- REQ-T08-01 (show prints the token masked and its source, never in full; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02 (the variable of each credential is listed by `credentials show`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n\n**Behaviours to cover** (ticket acceptance criteria 1, 3 and 4):\n- `set_token` stores the token in the stand-in keyring under service `hscaffold`, and the output holds `STORED` for the name but never the token.\n- `show_token` after a set prints `CredentialToken.MASK`, the source `keyring` and the variable `HSCAFFOLD_GITHUB_TOKEN`, and never the token.\n- `show_token` with the variable set and a `RefusingKeyring` prints the source `environment`, and the keyring is not called.\n- `remove_token` twice prints `REMOVED`, then `NOTHING_TO_REMOVE`, and neither run raises.\n- `show_token` of a credential that is neither stored nor in the environment raises `SECredentialMissingError` unchanged.\n- `set_token` with an empty token raises `SECredentialEmptyError`.\n- At DEBUG (caplog), no record holds the token.\n\nUse fake tokens built at run time. Name tests as sentences. No `__init__.py`.\n\nCheck that the file loads: `uv run pytest --collect-only -q tests/credentials/test_manager.py`. The only expected failures are the imports of the pinned, not-yet-written modules: `hscaffold.credentials`, `hscaffold.models.credentials`, `keyring` (added by K01) and the K03 helpers. Report them.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest --collect-only -q tests/credentials/test_manager.py` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the hscaffold credentials command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/commands/credentials/test_credentials.py"
    ],
    "brief": "Write `TestCredentialsCommand` in `tests/commands/credentials/test_credentials.py`, the tests of `hscaffold.commands.credentials.credentials.CredentialsCommand` and of its registration in `HscaffoldCommand.application()`, which K13 implements. Pin them on the interface of this task.\n\n`tests/commands/` already holds 5 test files, so this test goes in the sub-folder `tests/commands/credentials/`, which mirrors `src/hscaffold/commands/credentials/`.\n\n**Specifications:**\n- REQ-T08-01 (set asks with no echo and stores under service `hscaffold`; show is masked with its source; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T01-06 (a command class holds no logic): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n\n**How to drive it:**\n- Build a `typer.Typer()` with a root callback, as `tests/commands/test_hscaffold.py` and `test_lifecycle.py` do.\n- Register `CredentialsCommand(store=CredentialStore(environment={...}, backend=StandInKeyring()))` on it (the K03 helpers, written in the same wave at the paths the interface pins), and run it with `typer.testing.CliRunner`.\n- Give the hidden prompt its token through `input=`.\n\n**Behaviours to cover** (ticket acceptance criteria 1, 3 and 4):\n- **Set:** `credentials set github` with `input=token + \"\\n\"` exits 0. The stand-in keyring holds the token under `(\"hscaffold\", \"github\")`, and `result.output` never holds the token (no echo).\n- **Show:** after set, `credentials show github` exits 0, and its output holds `********`, `keyring` and `HSCAFFOLD_GITHUB_TOKEN`, but not the token. With the variable in the store's environment and a `RefusingKeyring`, it prints `environment`.\n- **Remove twice:** `credentials remove github` twice exits 0 both times. The entry is gone after the first run, and the second prints that there is nothing to remove.\n- **Unknown name:** `credentials set nosuch` exits 2 (Typer's usage error).\n- **Missing:** `credentials show github` with nothing stored and no variable ends on `SECredentialMissingError`: `result.exception`, or exit code 1 when run under `ErrorReport.guard`.\n- **Registration:** `HscaffoldCommand().application()` has a registered group named `credentials` (`registered_groups`).\n\nUse fake tokens built at run time. Name tests as sentences. No `unittest.mock`. No `__init__.py`.\n\nCheck that the file loads: `uv run pytest --collect-only -q tests/commands/credentials`. The only expected failures are the imports of the pinned, not-yet-written modules, of `keyring` (added by K01) and of the K03 helpers: report them.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest --collect-only -q tests/commands/credentials` fails only on the import of the pinned, not-yet-written `hscaffold.commands.credentials`, `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Test that no token leaks at DEBUG, even after a forced failure",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/leaks/test_token_leaks.py"
    ],
    "brief": "Write `TestTokenLeaks` in `tests/credentials/leaks/test_token_leaks.py`, the test of ticket acceptance criterion 6.\n\nThe test logs at DEBUG with a known token, including after a forced failure. It then searches the standard output, the standard error, the log records and the written files: no line may hold the token. Pin it on the interface of this task. K13 makes it pass, once the store (K11), the manager (K12) and the command are in place.\n\n**Specifications:**\n- REQ-T08-03 (criteria 2, 3 and 6, and its Tests section): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- REQ-T08-02 (criterion 6): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- NFR-SEC-01 and NFR-SEC-02 (secrets found in the output, the logs and the files of a DEBUG run: 0): docs/specs/05-non-functional/security.md\n\n**How to drive it:** run the real engine wiring in-process.\n1. Create a `SecretMask` and call `LogSetup(environment={\"HSCAFFOLD_LOG_LEVEL\": \"DEBUG\"}, mask=mask).configure()`, as `HscaffoldCommand.main` does. In a fixture's teardown, remove the handler it adds to the `hscaffold` logger and restore the level.\n2. Install a `StandInKeyring` (the K03 helper, written in the same wave at the path the interface pins) as the process keyring with keyring's own `keyring.set_keyring(...)`. Restore the previous one with `keyring.set_keyring(previous)` in teardown.\n3. Run `HscaffoldCommand().application()` through `typer.testing.CliRunner`, or through `ErrorReport(mask).guard(...)`: read `hscaffold.terminal.error_report` to see how `guard` takes its arguments.\n4. Run with `monkeypatch.chdir(tmp_path)`.\n5. Capture stdout and stderr with `capfd` or `capsys` and the CliRunner result, and the records with `caplog` at DEBUG.\n\n**Scenarios:**\n- `credentials set github` with the token as hidden input, then `credentials show github`, then `credentials remove github`.\n- With `HSCAFFOLD_GITHUB_TOKEN` set to the token (`monkeypatch.setenv`): `credentials show github`.\n- **Forced failures:**\n  - `set` against `StandInKeyring(failing=True)`;\n  - `show` with the variable set to the empty string and a failing keyring;\n  - `show` against `keyring.backends.fail.Keyring()`, as on a Linux machine with no Secret Service.\n\nFor each scenario, assert that the token is in none of these: stdout, stderr, the CliRunner output, the text of each caplog record (`getMessage()`, `exc_text`), the message of any exception raised, and the bytes of every file under `tmp_path`. Use a token of at least 36 characters built at run time.\n\nName tests as sentences. Use `pytest.mark.parametrize` across scenarios where it reads well. No `unittest.mock`. No `__init__.py`.\n\nCheck that the file loads: `uv run pytest --collect-only -q tests/credentials/leaks`. The only expected failures are the imports of the pinned, not-yet-written modules, of `keyring` (added by K01) and of the K03 helpers: report them.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest --collect-only -q tests/credentials/leaks` fails only on the import of the pinned, not-yet-written `hscaffold.commands.credentials`, `hscaffold.credentials` or `hscaffold.models.credentials` modules, of `keyring`, or of the K03 helpers in `tests/credentials/keyrings/`.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Acceptance test: harness.yaml refuses a token and accepts a credential or variable name",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/harness_files/test_tokens.py"
    ],
    "brief": "Write `TestHarnessFileTokens` in `tests/credentials/harness_files/test_tokens.py`, the acceptance test of ticket acceptance criterion 7.\n\nGiven a `harness.yaml` with a field that holds a token, loading it refuses it, naming the field and never the value. A credential name or a variable name is accepted.\n\nThe code that does this already exists:\n- `HarnessSection.validate_keys` refuses a key that names a credential with `SEHarnessConfigCredential` (T0.06).\n- `CredentialScan.scan_config` refuses a value that looks like a token (known host prefixes, `TokenCheck`) with `SESetupReplayCredentialError` when `hscaffold init --config` replays a file (T2.08).\n\nThis ticket proves them against REQ-T08-03 and BR-F1-06, without changing them. **Do not change any file of `src/`.** If a test fails on the existing code, report it in `blocked_by` with the failing assertion, rather than working around it.\n\n**Specifications:**\n- BR-F1-06: docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md\n- REQ-T08-03 (criterion 1): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-02: docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n\n**Tests:**\n- A valid `harness.yaml` written to `tmp_path`, with a `git.token: <token>` key, is refused by `HarnessConfigFile().load(path)` with `SEHarnessConfigCredential`. The message names `git.token`, never the token, and the exit code is `ExitCode.USAGE`. No caplog record at DEBUG holds the token.\n- A valid configuration whose `project.description` holds a token with a known prefix (`ghp_`, `glpat-`, `github_pat_`, parametrised) loads. `CredentialScan().scan_config(config)` then refuses it with `SESetupReplayCredentialError`, naming `project.description` and never the token.\n- A `project.description` of `github` (a credential name) or `HSCAFFOLD_GITHUB_TOKEN` (a variable name) is accepted by both `load` and `scan_config`.\n- `HarnessSection.is_credential(\"github-key\")` is False (a key ending `-key` names a keyring entry), and `HarnessSection.is_credential(\"token\")` is True.\n\nTo write a valid `harness.yaml`, read `tests/config/test_harness_config_file.py` and `tests/setup/replays/test_replay.py`, and reuse their shape: build the text in the test or in a fixture of this file. Use fake tokens built at run time. Name tests as sentences. No `unittest.mock`. No `__init__.py`.\n\nInterface (the tests and the code meet on it): Existing code only. Nothing new is implemented for this test (T0.06, T2.06, T2.08):\n- hscaffold.config.harness_config_file.HarnessConfigFile(logger: Optional[Logger] = None)\n    def load(self, path: Path) -> HarnessConfig   # raises the SEInvalidHarnessConfigException subclass the model raised, its cause prefixed with the path\n    def validate(self, data: JsonValue) -> HarnessConfig\n- hscaffold.models.config.harness_section.HarnessSection(BaseModel)\n    KEYRING_SUFFIX: ClassVar[str] = \"-key\"; CREDENTIAL_WORDS: ClassVar[Tuple[str, ...]]\n    @staticmethod def is_credential(key: str) -> bool\n- hscaffold.models.config.harness_config.exceptions.SEHarnessConfigCredential(SEInvalidHarnessConfigException)   # ExitCode.USAGE\n- hscaffold.models.config.harness_config.harness_config.HarnessConfig(HarnessSection)\n- hscaffold.modules.setup.credential_scans.credential_scan.CredentialScan(tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None)\n    def find_credential(self, config: HarnessConfig) -> Optional[str]\n    def scan_config(self, config: HarnessConfig) -> None   # raises SESetupReplayCredentialError, from hscaffold.modules.setup.replays.exceptions\n- hscaffold.modules.setup.tokens.token_check.TokenCheck(logger: Optional[Logger] = None)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]]; TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def looks_like_token(self, value: str) -> bool\n- hscaffold.exceptions.enums.ExitCode (USAGE, FAILURE)",
    "done_when": "`uv run pytest tests/credentials/harness_files -n 2` passes against the existing code, with no change to `src/`.",
    "interface": "Existing code only. Nothing new is implemented for this test (T0.06, T2.06, T2.08):\n- hscaffold.config.harness_config_file.HarnessConfigFile(logger: Optional[Logger] = None)\n    def load(self, path: Path) -> HarnessConfig   # raises the SEInvalidHarnessConfigException subclass the model raised, its cause prefixed with the path\n    def validate(self, data: JsonValue) -> HarnessConfig\n- hscaffold.models.config.harness_section.HarnessSection(BaseModel)\n    KEYRING_SUFFIX: ClassVar[str] = \"-key\"; CREDENTIAL_WORDS: ClassVar[Tuple[str, ...]]\n    @staticmethod def is_credential(key: str) -> bool\n- hscaffold.models.config.harness_config.exceptions.SEHarnessConfigCredential(SEInvalidHarnessConfigException)   # ExitCode.USAGE\n- hscaffold.models.config.harness_config.harness_config.HarnessConfig(HarnessSection)\n- hscaffold.modules.setup.credential_scans.credential_scan.CredentialScan(tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None)\n    def find_credential(self, config: HarnessConfig) -> Optional[str]\n    def scan_config(self, config: HarnessConfig) -> None   # raises SESetupReplayCredentialError, from hscaffold.modules.setup.replays.exceptions\n- hscaffold.modules.setup.tokens.token_check.TokenCheck(logger: Optional[Logger] = None)\n    TOKEN_PREFIXES: ClassVar[Tuple[str, ...]]; TOKEN_CHARS_MIN: ClassVar[int] = 32\n    def looks_like_token(self, value: str) -> bool\n- hscaffold.exceptions.enums.ExitCode (USAGE, FAILURE)",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests of the real keyring round trip and of its CI job",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/credentials/real_keyrings/test_real_keyring.py",
      "tests/credentials/real_keyrings/test_keyring_job.py"
    ],
    "brief": "Write two test files for the round trip through the operating system's real keyring on Windows, macOS and Linux in CI (ticket acceptance criterion 1; REQ-T08-01, Measure: \"Round trip (set, read, remove) passed on the three systems in CI: 3 of 3\"). The `keyring` library is added by K01 after this wave: write against the pinned interface.\n\n**Specifications:**\n- REQ-T08-01 (Tests: \"A test stores, reads and removes a token through the real keyring of each CI system (Windows, macOS, and Linux with a Secret Service)\"): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- Platforms budget (3 systems of the CI matrix): docs/specs/05-non-functional/platforms.md\n\n**1. `tests/credentials/real_keyrings/test_real_keyring.py`:** one `TestRealKeyring` class, decorated with `pytest.mark.skipif(os.environ.get(\"HSCAFFOLD_REAL_KEYRING\") != \"1\", reason=...)`, so that the default suite never touches the machine's keyring. Use `CredentialStore(environment={})` with its default backend, the real `keyring.get_keyring()`.\n- `save_token(CredentialName.GITHUB, token)`, then `read_token` gives the same `secret()` with source `KEYRING`.\n- `delete_token` returns True, a second `delete_token` returns False, and `read_token` then raises `SECredentialMissingError`.\n- Clean up in a fixture's teardown, so the entry never survives a failure.\n\nUse a random token built at run time (`secrets.token_hex`).\n\n**2. `tests/credentials/real_keyrings/test_keyring_job.py`:** one `TestKeyringJob` class that reads `.github/workflows/ci.yml` with `yaml.safe_load` and checks the job `keyring` that K14 adds. Read `tests/packaging/freeze/test_job.py` and `tests/ci/workflows/helpers.py` for how the existing job tests read the workflow. Check that the job:\n- `needs: scope`, with `if: needs.scope.outputs.code == 'true'`;\n- has `timeout-minutes`;\n- uses `strategy.matrix.os: ${{ fromJSON(needs.scope.outputs.systems) }}` with `fail-fast: false`;\n- runs on `${{ matrix.os }}`;\n- sets `HSCAFFOLD_REAL_KEYRING: \"1\"`;\n- has a step that runs `pytest tests/credentials/real_keyrings`;\n- has a Linux-only step (`if: runner.os == 'Linux'`) that installs `gnome-keyring` and runs the tests inside `dbus-run-session` after unlocking `gnome-keyring-daemon`.\n\nName tests as sentences. No `unittest.mock`. No `__init__.py`.\n\nCheck that the files load: `uv run pytest --collect-only -q tests/credentials/real_keyrings`. The only expected failures are the imports of the pinned, not-yet-written modules and of `keyring` (added by K01): report them.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest --collect-only -q tests/credentials/real_keyrings` fails only on the import of the pinned, not-yet-written `hscaffold.credentials` or `hscaffold.models.credentials` modules, or of `keyring`.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 1
  },
  {
    "id": "K01",
    "title": "Add the keyring library to the engine's dependencies",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "pyproject.toml",
      "uv.lock"
    ],
    "brief": "Add the `keyring` library to the engine's runtime dependencies, as D19 says the keyring library is a dependency of the engine. The stand-in keyrings of K03 (`tests/credentials/keyrings/`), written in wave 1, subclass `keyring.backend.KeyringBackend`: they are the tests this task makes load.\n\n**Specifications:**\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\n**What to do:**\n1. In `pyproject.toml`, add `\"keyring>=25\"` to `[project] dependencies`, beside `typer`, `pydantic`, `pyyaml` and `rich`. The engine supports Python 3.11 and later, and keyring 25 supports 3.11.\n2. Run `uv lock` so that `uv.lock` holds keyring and its per-system dependencies (pywin32-ctypes on Windows, SecretStorage and jeepney on Linux, jaraco.*). Change nothing else in the lock.\n3. Run `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"`. If mypy reports missing stubs for `keyring`, add a `[[tool.mypy.overrides]]` entry with `module = [\"keyring\", \"keyring.*\"]` and `ignore_missing_imports = true`. If it reports nothing about keyring, add nothing.\n\nThe two files are one unit (LV-P0-02): no other task touches them. Write no Python code.",
    "done_when": "`uv sync --locked` succeeds, `uv run python -c \"import keyring.backend, keyring.errors, keyring.backends.fail\"` exits 0, and `uv run python -c \"import sys; sys.path.insert(0, '.'); from tests.credentials.keyrings.stand_in_keyring import StandInKeyring; from tests.credentials.keyrings.refusing_keyring import RefusingKeyring; StandInKeyring(); RefusingKeyring()\"` exits 0.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Credential models: names, sources and the token",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/models/credentials/__init__.py",
      "src/hscaffold/models/credentials/enums.py",
      "src/hscaffold/models/credentials/tokens/__init__.py",
      "src/hscaffold/models/credentials/tokens/token.py",
      "src/hscaffold/models/credentials/tokens/exceptions/__init__.py",
      "src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py"
    ],
    "brief": "Implement the Pydantic models of the credential in `src/hscaffold/models/credentials/`, exactly as the interface of this task pins them, so that K02's tests pass.\n\n**Specifications:**\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D37 (models layer, no classmethod): docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md\n- REQ-T01-06 (AGENT.md): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\n**Rules (AGENT.md, the Harness-Scaffold section first):**\n- **Imports and logging:** `models/` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n- **One class per file:**\n  - the enums share `models/credentials/enums.py`, sorted by name, each `@unique`, with its members listed under `Attributes:`;\n  - the model exceptions share `tokens/exceptions/credential_token_exceptions.py`, with the base `SEInvalidCredentialTokenException` first, then the others sorted by name;\n  - `tokens/exceptions/__init__.py` re-exports them in a sorted `__all__`.\n- **Entity folder:** the files of `tokens/` start with `token`, so the model file is `tokens/token.py`.\n- **Fields and validators:** every field has `Field(description=...)` and a `validate_<field>` `@field_validator(mode=\"before\")` with no `@classmethod` (ruff is configured for it). Each validator raises its own exception and rejects `bool` and other types. `value` is a `SecretStr`, stripped, never empty.\n- **Messages never quote the token:**\n  - the value error's cause is \"Invalid value: an empty token.\" or \"Invalid value: a <type> where a token is expected.\", with no `{value!r}`;\n  - the name and source errors may quote what was given, as in `Invalid name: {value!r}.`;\n  - each message has one sentence per line, the first line ending with `# noqa: E501` when there are two.\n- **Model config and methods:** `model_config = ConfigDict(extra=\"forbid\", frozen=True)`. `variable_of` is a `@staticmethod`. `variable` and `masked` are `@property` under the Publicly Exposed Methods banner.\n- **Docstrings:** Google style on every class and method, with `Attributes:`, `Args:`, `Returns:` and `Raises:`.\n- **Imports:** `from __future__ import annotations` first. Imports in their commented groups. `Optional`, `List` and `Union` from `typing`, never `|`.\n- **Prose:** British English and no em dash.\n\n`src/hscaffold/models/README.md` is a container README: do not edit it, as `ticket_tree.py integrate` redraws it.\n\nInterface (the tests and the code meet on it): Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\n1. hscaffold.models.credentials.enums\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)\n   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"\n   VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"\n   MASK: ClassVar[str] = \"********\"\n   name: CredentialName = Field(description=...)   # required. validate_name (mode=\"before\"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName\n   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource\n   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue\n   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace(\"-\", \"_\") + VARIABLE_SUFFIX, e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)\n   @property def masked(self) -> str   # always MASK: no character of the token is shown\n   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only\n   str() and repr() of a CredentialToken never show the token (SecretStr).",
    "done_when": "`uv run pytest tests/models/credentials -n 2` passes, `uv run mypy src/hscaffold/models/credentials` reports no error, `uv run ruff check src/hscaffold/models/credentials` is clean, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Models layer (D37): `hscaffold.models` imports only `hscaffold.models` and `hscaffold.exceptions`, and never logs.\n\n1. hscaffold.models.credentials.enums\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (its __init__.py re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # inherits EXIT_CODE = ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)\n   Each is built as Exc(cause: str, action: str) (hscaffold.exceptions.SEException). SECredentialTokenInvalidValue never quotes the value: its cause names the field `value` and says it is empty or of the wrong type (type(value).__name__).\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"\n   VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"\n   MASK: ClassVar[str] = \"********\"\n   name: CredentialName = Field(description=...)   # required. validate_name (mode=\"before\"): a CredentialName, or one of its values (stripped). Anything else (None, bool, number, unknown text) raises SECredentialTokenInvalidName\n   source: CredentialSource = Field(description=...)   # required. validate_source: the same rule, raising SECredentialTokenInvalidSource\n   value: SecretStr = Field(description=...)   # required. validate_value: a str or a SecretStr, stripped. Empty, whitespace-only, None or another type raises SECredentialTokenInvalidValue\n   @staticmethod def variable_of(name: CredentialName) -> str   # VARIABLE_PREFIX + name.value.upper().replace(\"-\", \"_\") + VARIABLE_SUFFIX, e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str   # CredentialToken.variable_of(self.name)\n   @property def masked(self) -> str   # always MASK: no character of the token is shown\n   def secret(self) -> str   # the token in clear, self.value.get_secret_value(), for an adapter only\n   str() and repr() of a CredentialToken never show the token (SecretStr).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Credential store: environment first, then the keyring, every token masked",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K03",
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/credentials/store.py",
      "src/hscaffold/credentials/exceptions/__init__.py",
      "src/hscaffold/credentials/exceptions/credential_errors.py"
    ],
    "brief": "Implement `CredentialStore` and the `SECredentialError` family in `src/hscaffold/credentials/`, exactly as the interface of this task pins them, so that K04's tests pass. K09's real-keyring test also passes on a machine with a keyring and `HSCAFFOLD_REAL_KEYRING=1`.\n\n**Specifications:**\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-03 (remove twice does nothing): docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- T8 Credentials and safety: docs/specs/03-technical/t08-credentials-and-safety/README.md\n- Repository layout (`credentials/` holds the keyring and the environment variables): docs/specs/03-technical/repository-layout.md\n\n**Rules (AGENT.md, the Harness-Scaffold section first):**\n- **Error family:**\n  - `exceptions/credential_errors.py` holds `SECredentialError(SEError)` first, then its subclasses sorted by name. `SECredentialEmptyError` sets `EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE`.\n  - `exceptions/__init__.py` re-exports them in a sorted `__all__`.\n  - Callers import from `hscaffold.credentials.exceptions`.\n- **Messages:**\n  - Each error's cause and action name the credential, `hscaffold credentials set <name>` and the variable `HSCAFFOLD_<NAME>_TOKEN`, and never the token. Example cause: \"No github token in HSCAFFOLD_GITHUB_TOKEN nor in the keyring.\" Example action: \"Run hscaffold credentials set github, or set HSCAFFOLD_GITHUB_TOKEN.\"\n  - For a keyring that is unavailable, the cause says the keyring cannot be used, and logs and messages quote only `type(error).__name__`.\n  - Use the `exception-and-log-messages` skill: one sentence per line, and `# noqa: E501` on the first line.\n- **Logging:**\n  - The store takes its logger last, `self.logger = logger if logger else getLogger(__name__)`.\n  - It logs DEBUG for each decision, INFO for what was read, stored or removed (name, source and variable only), WARNING for an empty variable (naming it), and ERROR just before each raise.\n  - **Never log a value**, lazy arguments only, and `raise ... from error`.\n- **Keyring:**\n  - `from keyring.backend import KeyringBackend`, and `keyring.errors.KeyringError` and `PasswordDeleteError`.\n  - Catch `PasswordDeleteError` before `KeyringError`.\n  - Resolve `keyring.get_keyring()` lazily, in a private helper, only when the keyring is first needed. Never resolve it when the variable is used.\n  - Never write a token to a file.\n- **Masks:** a private helper gives the masks. It returns the given ones, or, when none were given, the `SecretMask` instances among `handler.filters` of every handler of `logging.getLogger(LogSetup.LOGGER_NAME)`. Register each value read or stored with every mask.\n- **Class layout:** constants (`SERVICE`, `SET_COMMAND`) as `ClassVar`s above the constructor, then the Internal Helpers banner (names starting with `_`), then the Publicly Exposed banner. Sync methods only.\n- **Docstrings:** Google style on every class and method, private ones included, with `Raises:` on each method that raises.\n- **Typing:** `Optional`, `Mapping` and `Sequence` from `typing`. No `Any`, no `object`, no `|`. `from __future__ import annotations` first, and imports in their commented groups.\n- **Prose:** British English and no em dash.\n\nLeave `src/hscaffold/credentials/__init__.py` empty as it is. Do not touch `README.md`: K15 rewrites it.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest tests/credentials/test_store.py tests/credentials/real_keyrings -n 2` passes (the real-keyring test skipped), `uv run mypy src/hscaffold/credentials` reports no error, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "CredentialStore prints: set, show masked with its source, remove",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11"
    ],
    "files": [
      "src/hscaffold/credentials/store.py",
      "tests/credentials/test_store.py",
      "tests/credentials/test_manager.py"
    ],
    "brief": "Fold the printing into `CredentialStore` in `src/hscaffold/credentials/store.py`, as one class per entity (AGENT.md, the plan change approved after the first run stopped on `one-class-per-entity`). **Never write `src/hscaffold/credentials/manager.py`, nor a `CredentialManager` class.** `CredentialStore` is the class the `hscaffold credentials` command calls: it drives the keyring and prints one line per action through the terminal kit (`TerminalConsole.line` with a `LineKind`).\n\n**1. `src/hscaffold/credentials/store.py`:** add the `STORED`, `SHOWN`, `REMOVED` and `NOTHING_TO_REMOVE` texts, the `console` argument (before the logger, `TerminalConsole()` when `None`) and `set_token`, `show_token` and `remove_token`, exactly as the interface of this task pins them. Change none of the existing behaviour of `read_token`, `save_token` and `delete_token`.\n\n**2. The tests of `tests/credentials/test_manager.py`** (K05's, integrated): move each into the `TestCredentialStore` class of `tests/credentials/test_store.py`, building `CredentialStore(..., console=console)` where they built `CredentialManager(store=store, console=console)`, and `CredentialStore.STORED` and so on where they read `CredentialManager.STORED`. Keep every assertion and every test name, merge the fixtures without duplicating one, then delete `tests/credentials/test_manager.py`.\n\n**Specifications:**\n- REQ-T08-01 (show prints the token masked and its source, never in full; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02 (the variable is listed by `credentials show`): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n\n**Rules (AGENT.md):**\n- **Construction and logging:** build the default `TerminalConsole()` in the constructor when `None`, never passing a logger. The logger is the last argument and is stored by the class itself. Log DEBUG before and INFO after each action, with the name and the source only, **never the token**. Lazy arguments.\n- **Layout:** the texts are `ClassVar`s above the constructor. Public methods go under the Publicly Exposed banner. Sync only.\n- **Errors:** let the store's errors propagate. `ErrorReport.guard` reports them, masked.\n- **Style:** Google docstrings everywhere. `from __future__ import annotations` first. Imports in their commented groups. British English, no em dash.\n\nDo not touch `README.md`: K15 rewrites it.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest tests/commands tests/credentials -n 2` passes (the real-keyring test skipped), `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` reports no error, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "CI job: the real keyring round trip on each system",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K11"
    ],
    "files": [
      ".github/workflows/ci.yml"
    ],
    "brief": "Add a `keyring` job to `.github/workflows/ci.yml` that runs `tests/credentials/real_keyrings` against the real keyring of each system: Keychain on macOS, Credential Manager on Windows, and Secret Service on Linux. The job must pass K09's `tests/credentials/real_keyrings/test_keyring_job.py`, and the existing `tests/ci/workflows/test_ci_workflow.py`, which wants every job to need `scope` and to have a `timeout-minutes`.\n\n**Specifications:**\n- REQ-T08-01 (Measure: round trip passed on the three systems in CI, 3 of 3; Tests: the real keyring of each CI system, Linux with a Secret Service): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- Platforms budget: docs/specs/05-non-functional/platforms.md\n\n**The job,** modelled on the `freeze` job:\n- `name: Keyring · ${{ matrix.os }}`, `needs: scope`, `if: needs.scope.outputs.code == 'true'`.\n- `runs-on: ${{ matrix.os }}`, `timeout-minutes: 15`.\n- `strategy: {fail-fast: false, matrix: {os: ${{ fromJSON(needs.scope.outputs.systems) }}}}`.\n- Job-level `env: HSCAFFOLD_REAL_KEYRING: \"1\"`.\n- **Steps:**\n  1. `actions/checkout@v5`.\n  2. `astral-sh/setup-uv@v6` with Python \"3.11\" and its cache.\n  3. `uv sync --locked`.\n  4. A Linux-only install step, `if: runner.os == 'Linux'`: `sudo apt-get update && sudo apt-get install -y gnome-keyring dbus-x11`.\n  5. A Linux-only test step that runs `dbus-run-session -- bash -c \"echo -n 'ci' | gnome-keyring-daemon --unlock --components=secrets && uv run pytest tests/credentials/real_keyrings -p no:xdist\"`.\n  6. A non-Linux test step, `if: runner.os != 'Linux'`, that runs `uv run pytest tests/credentials/real_keyrings -p no:xdist`.\n\nThe main `checks` job runs the whole suite without the variable, so the real-keyring test is skipped there. Add a comment line at the top of the file naming the new job, in the style of the existing header comments. Change nothing else.",
    "done_when": "`uv run pytest tests/credentials/real_keyrings/test_keyring_job.py tests/ci/workflows -n 2` passes, and `.github/workflows/ci.yml` parses with `yaml.safe_load`.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K13",
    "title": "The hscaffold credentials command and its registration",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K07",
      "K12"
    ],
    "files": [
      "src/hscaffold/commands/credentials/__init__.py",
      "src/hscaffold/commands/credentials/credentials.py",
      "src/hscaffold/commands/hscaffold.py"
    ],
    "brief": "Implement `CredentialsCommand` in `src/hscaffold/commands/credentials/credentials.py`, and register it in `HscaffoldCommand.application()` (`src/hscaffold/commands/hscaffold.py`), exactly as the interface of this task pins them, so that K06's and K07's tests pass.\n\n`src/hscaffold/commands/` already holds 5 Python files, the limit. The command therefore goes in the sub-folder `commands/credentials/`, with an empty `__init__.py`, as `commands/init/init.py` does.\n\n**Specifications:**\n- REQ-T08-01 (`hscaffold credentials set` asks with no echo; show is masked with its source; remove twice does nothing): docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T01-06 (a command class holds no logic): docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n- Repository layout (`commands/` holds no logic): docs/specs/03-technical/repository-layout.md\n\n**Rules (AGENT.md, the Harness-Scaffold section):**\n- **Typer:** Typer is imported only in `commands/`.\n- **No logic:** the command class holds no branch, loop, `try`, `with` or comprehension. Its only `if` is the logger default. The constructor keeps `self.store = store or CredentialStore()`, and each method calls `self.store`.\n- **The token:** it is read by `typer.prompt(self.TOKEN_QUESTION, hide_input=True)` inside `set_credential`, so it is never echoed and never an option or an argument.\n- **The name:** the argument is typed `CredentialName`, so Typer refuses an unknown name with exit code 2.\n- **Registration:** `register` builds a sub-application with `no_args_is_help=True` and adds it with `app.add_typer`.\n- **Logging:** each method logs DEBUG with the name only. Logger last. Never pass a logger when creating a class.\n- **Texts:** `HELP` texts as `ClassVar`s. Write usage and exit codes under `Notes:` in the class docstring, as `InitCommand` does.\n- **`hscaffold.py`:** add `CredentialsCommand().register(app)` to `application()`, and the credentials command to its `Returns:` docstring. Change nothing else.\n- **Style:** Google docstrings everywhere. `from __future__ import annotations` first. Imports in their commented groups. British English, no em dash.\n\nDo not touch `src/hscaffold/commands/README.md`: K16 updates it.\n\nInterface (the tests and the code meet on it): Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "done_when": "`uv run pytest tests/commands tests/credentials -n 2` passes (the real-keyring test skipped), `uv run mypy src tests --exclude \"^tests/(harness|ci)/\"` reports no error, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Third-party: keyring (added by K01). KeyringBackend is keyring.backend.KeyringBackend. KeyringError, PasswordDeleteError and NoKeyringError come from keyring.errors. keyring.backends.fail.Keyring is keyring's own backend for a machine with no keyring (no Secret Service): it raises NoKeyringError, a KeyringError, on every call.\n\n1. hscaffold.models.credentials.enums (models layer: imports only hscaffold.models and hscaffold.exceptions, never logs)\n   @unique class CredentialName(StrEnum): BITBUCKET = \"bitbucket\", GITHUB = \"github\", GITLAB = \"gitlab\", JIRA = \"jira\"\n   @unique class CredentialSource(StrEnum): ENVIRONMENT = \"environment\", KEYRING = \"keyring\"\n\n2. hscaffold.models.credentials.tokens.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/models/credentials/tokens/exceptions/credential_token_exceptions.py:\n   class SEInvalidCredentialTokenException(SEInvalidModelException)   # ExitCode.USAGE\n   class SECredentialTokenInvalidName(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidSource(SEInvalidCredentialTokenException)\n   class SECredentialTokenInvalidValue(SEInvalidCredentialTokenException)   # never quotes the value\n\n3. hscaffold.models.credentials.tokens.token: class CredentialToken(BaseModel)\n   model_config = ConfigDict(extra=\"forbid\", frozen=True)\n   VARIABLE_PREFIX: ClassVar[str] = \"HSCAFFOLD_\"; VARIABLE_SUFFIX: ClassVar[str] = \"_TOKEN\"; MASK: ClassVar[str] = \"********\"\n   name: CredentialName; source: CredentialSource; value: SecretStr   # all required, value stripped and never empty\n   @staticmethod def variable_of(name: CredentialName) -> str   # e.g. \"HSCAFFOLD_GITHUB_TOKEN\"\n   @property def variable(self) -> str\n   @property def masked(self) -> str   # always MASK\n   def secret(self) -> str   # self.value.get_secret_value()\n\n4. hscaffold.credentials.exceptions (re-exports in a sorted __all__), defined in src/hscaffold/credentials/exceptions/credential_errors.py:\n   class SECredentialError(SEError)   # base, ExitCode.FAILURE\n   class SECredentialEmptyError(SECredentialError)   # EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE. An empty or whitespace-only token given to set\n   class SECredentialKeyringError(SECredentialError)   # the keyring is unavailable (NoKeyringError, e.g. Linux with no Secret Service) or failed (any other KeyringError)\n   class SECredentialMissingError(SECredentialError)   # neither the variable nor the keyring holds the credential\n   Each is built as Exc(cause: str, action: str). The message (str(error)) of each names the credential (e.g. \"github\"), the command \"hscaffold credentials set github\" and the variable \"HSCAFFOLD_GITHUB_TOKEN\", and never holds the token.\n\n5. hscaffold.credentials.store: class CredentialStore\n   SERVICE: ClassVar[str] = \"hscaffold\"   # the keyring service. The keyring username is name.value\n   SET_COMMAND: ClassVar[str] = \"hscaffold credentials set\"\n   def __init__(self, environment: Optional[Mapping[str, str]] = None, backend: Optional[KeyringBackend] = None, masks: Optional[Sequence[SecretMask]] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n     - environment: os.environ when None.\n     - backend: when None, keyring.get_keyring() is resolved at the first keyring call. It is never resolved in the constructor, nor when the variable is used.\n     - masks: when None, the hscaffold.terminal.secret_mask.SecretMask filters attached to the handlers of logging.getLogger(LogSetup.LOGGER_NAME), that is \"hscaffold\". They are looked up at each registration, so a store made before LogSetup.configure() still masks.\n   def read_token(self, name: CredentialName) -> CredentialToken\n     - Reads environment[CredentialToken.variable_of(name)] first. When it is set and not blank: its stripped value, with source ENVIRONMENT, and the backend is never called nor resolved.\n     - When it is set and empty or whitespace-only: logs one WARNING whose message names the variable, then reads the keyring as if it were unset.\n     - Otherwise reads backend.get_password(SERVICE, name.value). A value gives source KEYRING. None raises SECredentialMissingError. A keyring.errors.KeyringError (NoKeyringError included) raises SECredentialKeyringError from the error.\n     - Registers the value with every mask before returning. Logs the source and the variable name, never the value.\n   def save_token(self, name: CredentialName, token: str) -> None\n     - Strips the token. An empty one raises SECredentialEmptyError, and the keyring is not called.\n     - Registers the token with every mask, then calls backend.set_password(SERVICE, name.value, token). A KeyringError raises SECredentialKeyringError. Never writes a file.\n   def delete_token(self, name: CredentialName) -> bool\n     - Calls backend.delete_password(SERVICE, name.value) and returns True when the entry is removed.\n     - keyring.errors.PasswordDeleteError (no entry) returns False and does nothing, so a second run does nothing (REQ-T01-03). Any other KeyringError raises SECredentialKeyringError.\n     - Never reads or changes the environment variable.\n\n6. CredentialStore also prints, as one class per entity (AGENT.md): there is no CredentialManager and no manager.py\n   STORED: ClassVar[str] = \"Stored the {name} token in the keyring.\"\n   SHOWN: ClassVar[str] = \"{name}: {masked}, from the {source}. Variable: {variable}.\"\n   REMOVED: ClassVar[str] = \"Removed the {name} token from the keyring.\"\n   NOTHING_TO_REMOVE: ClassVar[str] = \"No {name} token in the keyring: nothing to remove.\"\n   The constructor gains console: Optional[TerminalConsole] = None, before the logger   # TerminalConsole() when None\n   def set_token(self, name: CredentialName, token: str) -> None   # self.save_token(name, token), then console.line(LineKind.DONE, STORED.format(name=name.value))\n   def show_token(self, name: CredentialName) -> None   # token = self.read_token(name), then console.line(LineKind.INFORMATION, SHOWN.format(name=name.value, masked=token.masked, source=token.source.value, variable=token.variable))\n   def remove_token(self, name: CredentialName) -> None   # self.delete_token(name): True gives console.line(LineKind.DONE, REMOVED.format(name=name.value)), False gives console.line(LineKind.SKIPPED, NOTHING_TO_REMOVE.format(name=name.value))\n   The store's errors propagate unchanged. LineKind is hscaffold.terminal.themes.enums.LineKind. TerminalConsole is hscaffold.terminal.consoles.console.TerminalConsole.\n\n7. hscaffold.commands.credentials.credentials: class CredentialsCommand   # Typer only here. No branch, loop, try, with or comprehension\n   NAME: ClassVar[str] = \"credentials\"; HELP, SET_HELP, SHOW_HELP, REMOVE_HELP, NAME_HELP: ClassVar[str]; TOKEN_QUESTION: ClassVar[str] = \"Token\"\n   def __init__(self, store: Optional[CredentialStore] = None, logger: Optional[Logger] = None) -> None   # self.store = store or CredentialStore(): a BoolOp, no branch\n   def register(self, app: typer.Typer) -> None   # builds typer.Typer(name=NAME, help=HELP, no_args_is_help=True) with the commands \"set\" (set_credential), \"show\" (show_credential) and \"remove\" (remove_credential), then calls app.add_typer(sub, name=NAME, help=HELP)\n   def set_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.set_token(name, typer.prompt(self.TOKEN_QUESTION, hide_input=True)). No echo. No option or argument ever holds the token\n   def show_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.show_token(name)\n   def remove_credential(self, name: Annotated[CredentialName, typer.Argument(help=CredentialsCommand.NAME_HELP)]) -> None   # self.store.remove_token(name)\n   Typer refuses an unknown name (exit code 2). SE errors propagate to ErrorReport.guard: exit code 1, or 2 for SECredentialEmptyError.\n   hscaffold.commands.hscaffold.HscaffoldCommand.application() calls CredentialsCommand().register(app), so \"hscaffold credentials set|show|remove <name>\" works and application.registered_groups holds a group named \"credentials\".\n\n8. Test helpers (tests only, no __init__.py):\n   tests/credentials/keyrings/stand_in_keyring.py: class StandInKeyring(KeyringBackend), an in-memory keyring\n     priority = 1 (a class attribute, or keyring's classproperty)\n     def __init__(self, failing: bool = False) -> None\n     entries: Dict[Tuple[str, str], str]   # (service, username) -> password\n     calls: List[str]   # names of the methods called, in order\n     def get_password(self, service: str, username: str) -> Optional[str]\n     def set_password(self, service: str, username: str, password: str) -> None\n     def delete_password(self, service: str, username: str) -> None   # raises keyring.errors.PasswordDeleteError when there is no entry\n     With failing=True, the three methods record the call, then raise keyring.errors.KeyringError (a forced failure).\n   tests/credentials/keyrings/refusing_keyring.py: class RefusingKeyring(KeyringBackend). It fails the test on any call.\n     priority = 1\n     def __init__(self) -> None\n     calls: List[str]\n     get_password, set_password and delete_password (the same signatures) record the call, then raise AssertionError(\"The keyring was called.\")",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "README and graph of credentials/",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/credentials/README.md",
      "src/hscaffold/credentials/.graphify/graph.svg",
      "src/hscaffold/credentials/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/git/bitbucket/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/git/bitbucket/.graphify/graph.svg",
      "src/hscaffold/adapters/git/github/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/git/github/.graphify/graph.svg",
      "src/hscaffold/adapters/git/gitlab/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/git/gitlab/.graphify/graph.svg",
      "src/hscaffold/adapters/git/plain/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/git/plain/.graphify/graph.svg",
      "src/hscaffold/adapters/pm/github_projects/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/pm/github_projects/.graphify/graph.svg",
      "src/hscaffold/adapters/pm/gitlab/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/pm/gitlab/.graphify/graph.svg",
      "src/hscaffold/adapters/pm/jira/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/adapters/pm/jira/.graphify/graph.svg",
      "src/hscaffold/modules/adoption/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/modules/adoption/.graphify/graph.svg",
      "src/hscaffold/modules/board/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/modules/board/.graphify/graph.svg",
      "src/hscaffold/modules/qa/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/modules/qa/.graphify/graph.svg",
      "src/hscaffold/modules/tickets/.graphify/GRAPH_REPORT.md",
      "src/hscaffold/modules/tickets/.graphify/graph.svg"
    ],
    "brief": "Rewrite `src/hscaffold/credentials/README.md`, today a three-line stub, in the shape of the root README, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/credentials`.\n\n**Specifications to link,** as relative links by their IDs:\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T08-03: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- BR-F1-06: docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md\n- T8: docs/specs/03-technical/t08-credentials-and-safety/README.md\n- The repository layout: docs/specs/03-technical/repository-layout.md\n\n**What the README says, from the code only:**\n- **Credentials:** the four names (`github`, `gitlab`, `bitbucket`, `jira`) and the variable of each (`HSCAFFOLD_GITHUB_TOKEN`...), in a table.\n- **Keyring entry:** service `hscaffold`, username the credential name.\n- **Read order:** the variable first, when set and not blank, with the keyring never called then. An empty variable gives a warning and the keyring is read. Then the keyring.\n- **Masking:** every token read or stored is registered with the `SecretMask` of the log handlers, and no token is written to a file, a log or a message.\n- **Errors:** the three errors, with their exit codes and what each names.\n- **The printing:** what `CredentialStore` prints for set, show (masked, its source, its variable) and remove (a second run does nothing).\n- **The models** in `src/hscaffold/models/credentials/`: `CredentialName`, `CredentialSource` and `CredentialToken`.\n- **The tests:** `tests/credentials/`, the stand-in keyrings, and the real-keyring test run only with `HSCAFFOLD_REAL_KEYRING=1` by the `keyring` CI job.\n- **A Mermaid diagram:** command, then `CredentialStore`, which prints each action and reads the environment first and then the keyring, with the `SecretMask` beside it.\n\nState the Proposed items as Proposed: the names, the service, the variable pattern and the empty-variable warning. Say that the `doctor` report of the source comes with the doctor ticket.\n\nDo not edit the container READMEs `src/hscaffold/README.md` and `src/hscaffold/models/README.md`: `ticket_tree.py integrate` redraws them. Write plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/credentials` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K17",
    "title": "README and graph of .github/workflows/ for the keyring job",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      ".github/workflows/README.md",
      ".github/workflows/.graphify/graph.svg",
      ".github/workflows/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `.github/workflows/README.md` for the new `keyring` job of `ci.yml`, following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder .github/workflows`.\n\n**Describe the job:**\n- it waits for `scope` and runs when the engine's code changed, on the systems the scope gives (Linux on a feature pull request, the three systems at night, at a release and on `full-matrix`);\n- it sets `HSCAFFOLD_REAL_KEYRING=1`;\n- on Linux, it installs `gnome-keyring` and runs the tests inside `dbus-run-session` with an unlocked Secret Service;\n- it runs `pytest tests/credentials/real_keyrings`, the set, read and remove round trip through the real keyring;\n- the main `checks` job skips that test.\n\nAdd the job to the Mermaid diagram and to the command list of the README, beside `freeze`.\n\n**Specifications to link,** as relative links by their IDs:\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- D19: docs/specs/06-decisions/technical/d19-os-keyring-and-environment-variables.md\n- The platforms budget: docs/specs/05-non-functional/platforms.md\n\nDescribe only what `ci.yml` does, in plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder .github/workflows` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K16",
    "title": "README and graph of commands/ for hscaffold credentials",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/graph.svg",
      "src/hscaffold/commands/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update `src/hscaffold/commands/README.md` for the new `hscaffold credentials` command (`commands/credentials/credentials.py`, `CredentialsCommand`, registered by `HscaffoldCommand.application()`), following the `readme` skill (`.claude/skills/readme/`) and TKT-29 (docs/harness/rules/tkt-29.md). Then redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`.\n\n**Add:**\n- the command to the status note, as built by T4.01;\n- its usage: `hscaffold credentials set|show|remove <name>`, with the names `github`, `gitlab`, `bitbucket` and `jira`;\n- that `set` asks for the token with no echo (a hidden Typer prompt, never an option or an argument), that `show` prints it masked with its source and its variable, and that `remove` does nothing on a second run;\n- the exit codes: 0, 1 for a missing credential or an unusable keyring, 2 for an unknown name or an empty token;\n- that it holds no logic and calls `CredentialStore` of `src/hscaffold/credentials/`;\n- the sub-folder `credentials/` in the structure, with the reason: `commands/` is at five files;\n- the tests in `tests/commands/credentials/`;\n- the credentials command in the Mermaid diagram.\n\n**Specifications to link,** as relative links by their IDs:\n- REQ-T08-01: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md\n- REQ-T08-02: docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-02-environment-variables-override-the-keyring-in-ci.md\n- REQ-T01-03: docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md\n- REQ-T01-06: docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md\n\nWrite that the command name and its actions are Proposed. Describe only what the code and the specifications say, in plain British English with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
