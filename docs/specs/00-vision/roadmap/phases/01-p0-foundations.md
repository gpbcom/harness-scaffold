🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P0: Foundations

# 🛣️ P0: Foundations

**Status:** ✅ specified

> [!NOTE]
> P0 builds what every later ticket stands on: the repository with its layout, licence, coding rules and three-system CI, the engine's core (`hscaffold --version`, the `harness.yaml` model, the registry, the logging), the terminal kit and a first frozen binary.
> It delivers no feature of its own: the managed files and AI coding tools come in P1, the wizard in P2, and every install channel in P9.

## <a id="goal"></a>🎯 Goal

At the end of P0, an [U07 Adapter contributor](../../../01-users/personas/u07-adapter-contributor.md) and the agents that build Harness-Scaffold can start any ticket of P1 on a repository that already has its shape:

- **The layout of the repository.** `src/hscaffold/`, `tests/`, `packaging/`, `docs/`, `assets/` and `.github/workflows/`, as [Repository layout](../../../03-technical/repository-layout.md) draws it, under one uv project with the licence Apache-2.0 ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)).
- **The coding rules of the project the engine was extracted from, enforced.** The rules of the source project's `AGENT.md` ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [T1](../../../03-technical/t01-engine-core/README.md): REQ-T01-06) with the convention tests that fail on a broken file, so that agents write code the way the rules say from the first ticket.
- **CI on Windows, macOS and Linux.** Every pull request runs lint, format, type check and tests on the three systems ([T9](../../../03-technical/t09-terminal-experience/README.md): REQ-T09-04). Since [D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md), a pull request runs on Linux, and the three systems run every night and at each release.
- **A bootstrap harness.** A copy of the source project's harness adapted to this repository ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)), so that P1 to P4 are planned, run and reviewed by tickets, until the engine does it itself.
- **The engine's core.** An installable package with its `hscaffold` command ([T1 Engine core](../../../03-technical/t01-engine-core/README.md): REQ-T01-01), the validated `harness.yaml` model (REQ-T01-02), the registry of language packs and adapters (REQ-T01-05) and logs that never change stdout (REQ-T01-04).
- **The terminal kit.** Theme, prompts, progress bars, plain and non-interactive output ([T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md)), ready for the wizard of P2.
- **A first frozen binary.** `hscaffold --version` runs from a cx_Freeze build on the three systems with no Python installed ([T10](../../../03-technical/t10-distribution/README.md): REQ-T10-01 started, [D17](../../../06-decisions/distribution/d17-install-channels.md)).
- **A documentation base.** The README in the shape of the source project's with the logo placeholder ([D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)) and the MkDocs Material site skeleton ([D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [T1 Engine core](../../../03-technical/t01-engine-core/README.md) and [T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md), built in full for what P0 needs. Foundations of [T10 Distribution](../../../03-technical/t10-distribution/README.md) (the first frozen binary) and [T11 Documentation](../../../03-technical/t11-documentation/README.md) (the README and site skeletons). No functional capability (F1 to F8) is built.

**Technical requirements and interfaces touched**

| Item | What P0 builds | Closed in |
| --- | --- | --- |
| REQ-T01-01 ([T1](../../../03-technical/t01-engine-core/README.md)) | The package `harness-scaffold` and its one command `hscaffold` | P0 |
| REQ-T01-02 ([T1](../../../03-technical/t01-engine-core/README.md)), I-T01-02 | The `harness.yaml` model with its validation and clear errors (E-F1-01, [F1](../../../02-functional/f01-project-setup/README.md)) | P0, sections added by P1 to P4 |
| REQ-T01-03 ([T1](../../../03-technical/t01-engine-core/README.md)) | The rule that a command runs again and does nothing twice, tested on the first commands | P0, kept by every later phase |
| REQ-T01-04 ([T1](../../../03-technical/t01-engine-core/README.md)) | Logs on stderr, a stable stdout | P0 |
| REQ-T01-05 ([T1](../../../03-technical/t01-engine-core/README.md)), I-T01-03 | The registry that finds packs and adapters through entry points, third-party ones included | P0, filled by P1 and P2 |
| REQ-T01-06 ([T1](../../../03-technical/t01-engine-core/README.md)), I-T01-01 | The code follows the source project's `AGENT.md`, the command line interface | P0, kept by every ticket |
| REQ-T09-01 to REQ-T09-06 ([T9](../../../03-technical/t09-terminal-experience/README.md)) | Rich prompts, summaries and progress bars, no question when non-interactive, plain output without a TTY or with `NO_COLOR`, every terminal of the three systems, narrow terminals, errors that say what to do | P0, used by P2 |
| REQ-T10-01 ([T10](../../../03-technical/t10-distribution/README.md)) | The first frozen binary on the three systems | P9 (every platform, every channel) |
| REQ-T11-01, REQ-T11-02 ([T11](../../../03-technical/t11-documentation/README.md)) | The README skeleton with the logo placeholder, the MkDocs Material skeleton | P9 (manual, guides, publication at each release) |

**Decisions applied:** [D1](../../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D2](../../../06-decisions/vision/d2-python-with-rich-and-typer.md), [D8](../../../06-decisions/vision/d8-apache-2-licence.md), [D17](../../../06-decisions/distribution/d17-install-channels.md), [D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md). **Questions waiting for the owner:** [Q1](../../../07-questions/q1-minimum-python-version.md) (the Python versions CI runs), [D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (the bootstrap harness).

**Out of scope:** the managed files, templates and AI coding tool adapters (P1), the language packs and the wizard (P2), the rules and specifications modules (P3), Git hosts, project management and credentials (P4), the orchestrator (P5), and the install channels and signing ([T10](../../../03-technical/t10-distribution/README.md), [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md), P9).

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E0.1 | Repository and rules | The layout, the licence, the convention tests of the source project's `AGENT.md`, CI on three systems and the bootstrap harness | Repository root, `tests/convention/`, `.github/workflows/` | 4: T0.01 to T0.04 | Folder skeletons with their READMEs; one convention test per rule; the CI matrix; the copy and adaptation of the harness |
| E0.2 | Engine core | The package and its command, the `harness.yaml` model, the registry, the logging and the error messages | `src/hscaffold/command/`, `src/hscaffold/core/config/`, `src/hscaffold/extension/registry/`, `tests/` | 4: T0.05 to T0.08 | Typer app and entry point; models and their six tests; entry-point discovery; logging set-up and error base classes |
| E0.3 | Terminal and packaging | The terminal kit and the first frozen binary | `src/hscaffold/core/terminal/`, `packaging/`, `.github/workflows/` | 2: T0.09 to T0.10 | Theme and prompts; progress bars; plain output; the cx_Freeze set-up and its CI job |
| E0.4 | Documentation base | The README skeleton, the logo placeholder and the MkDocs Material skeleton | `README.md`, `assets/`, `docs/`, `mkdocs.yml` | 1: T0.11 | README sections; site skeleton and navigation |

**Total: 4 epics, 11 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). P0 has three sprints: S01 to S03. With 11 tickets the third one holds three.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S01](#s01) | T0.01 Repository layout, uv workspace and Apache-2.0 licence · T0.02 Coding rules of the source project's AGENT.md and their convention tests · T0.03 CI on Windows, macOS and Linux · T0.04 Bootstrap harness to build Harness-Scaffold | The repository, its rules and its CI | A clean clone installs with `uv sync --locked`; a broken sample file fails the convention tests; CI is green on three systems; a ticket is planned by the bootstrap harness |
| [🗓️ S02](#s02) | T0.05 Package, entry point and `hscaffold --version` · T0.06 `harness.yaml` model and its validation · T0.07 Registry of language packs and adapters · T0.08 Logging and error messages | The engine's core | `hscaffold --version` prints its version; a bad `harness.yaml` is refused with a message that says what to do; a test package is found by the registry |
| [🗓️ S03](#s03) | T0.09 Terminal kit: theme, prompts, progress bars, plain and non-interactive output · T0.10 First frozen binary built by cx_Freeze on the three operating systems · T0.11 README skeleton with the logo placeholder, and the MkDocs Material site skeleton | The terminal kit, a first binary and the documentation base | A progress bar in colour, then plain with `NO_COLOR=1`; the frozen binary prints its version on three systems; the site builds |

**Total: 11 tickets** (S01 4, S02 4, S03 3).

### <a id="s01"></a>S01: the repository, its rules and its CI

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T0.01 Repository layout, uv workspace and Apache-2.0 licence | The folders of [Repository layout](../../../03-technical/repository-layout.md), each with a README saying what it holds, the uv project with its lock, and the `LICENSE` of Apache-2.0 ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)); once the owner confirms, the GitHub repository `gpbcom/harness-scaffold` created with the description and the 20 topics of [D31](../../../06-decisions/distribution/d31-repository-description-and-topics.md), kept in `.github/repository.yaml`; and, in the same step, the board: the GitHub project **Harness-Scaffold roadmap** with the six columns from 📥 Backlog to 🏁 Done, one milestone per phase, the `type:` and `phase:` labels, and one issue per phase, epic and ticket of the roadmap, epics and tickets as sub-issues, created from the roadmap pages by a one-off script, so that the tickets of P0 are on the board before the bootstrap harness of T0.04 moves them | `pyproject.toml`, `uv.lock`, `src/hscaffold/`, `tests/`, `packaging/`, `docs/`, `assets/`, `.github/workflows/`, `.github/repository.yaml` | `uv sync --locked` passes from a clean clone on Windows, macOS and Linux; `LICENSE` is the Apache License 2.0 text; every folder of the layout exists with its README; the repository's description and topics are those of `.github/repository.yaml` (`sdlc`, `bmad-method` and `spec-driven-development` among them); the board holds one issue per phase, epic and ticket of the roadmap, each carrying its ID, and creating it again adds nothing |
| T0.02 Coding rules of the source project's AGENT.md and their convention tests | The rules of `AGENT.md` ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), REQ-T01-06): one class per file, five Python files per folder, banners and order of methods, Google docstrings, typing, `SE` exceptions, logging, as tests that read the source | `tests/convention/`, `AGENT.md` | A deliberately broken fixture fails each rule once; `uv run pytest tests/convention -n 2` passes on the repository; a new empty package passes with no change to the tests |
| T0.03 CI on Windows, macOS and Linux | One workflow with a job per operating system running `ruff check`, `ruff format --check`, `mypy` and `pytest`, on the Python versions of [Q1](../../../07-questions/q1-minimum-python-version.md) | `.github/workflows/` | A pull request shows three green jobs; a test that fails only on one system turns that job red and blocks the merge (shown once on a throw-away branch) |
| T0.04 Bootstrap harness to build Harness-Scaffold | A copy of the source project's harness adapted to this repository: rules, agents, skills, hooks and scripts, so that tickets are written, planned, run and reviewed ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) | `.claude/`, `docs/tickets/` | `/ticket-plan T0.05` writes `docs/tickets/T0.05/TICKET.md` and `PLAN.md` for approval; the checks of the harness pass on the repository; the harness lists the engine's own replacement in P5 as its end |

### <a id="s02"></a>S02: the engine's core

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T0.05 Package, entry point and `hscaffold --version` | The package `harness-scaffold`, its Typer application and the `hscaffold` entry point ([T1](../../../03-technical/t01-engine-core/README.md): REQ-T01-01, I-T01-01), one command class per command | `pyproject.toml`, `src/hscaffold/command/` | `uv run hscaffold --version` prints the version and exits 0 on the three systems; `hscaffold --help` lists the commands built so far; running it twice gives the same output (REQ-T01-03) |
| T0.06 `harness.yaml` model and its validation | The models of I-T01-02 and E-F1-01: languages, Git host, project management, AI coding tools and scope, modules; each field validated, with an error that names the field and the value | `src/hscaffold/core/config/`, `src/hscaffold/model/core/config/`, `tests/core/config/`, `tests/model/core/config/` | A valid file loads and writes back unchanged; a wrong value is refused with its field and the expected values; an unknown key is refused; a field that would hold a credential is refused (BR-F1-06, [F1](../../../02-functional/f01-project-setup/README.md)); the models are Pydantic models in `src/hscaffold/model/core/config/` ([D37](../../../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)) |
| T0.07 Registry of language packs and adapters | The discovery of packs and adapters through entry points (REQ-T01-05, I-T01-03), first-party and third-party alike | `src/hscaffold/extension/registry/`, `src/hscaffold/model/extension/registry/`, `tests/extension/registry/`, `tests/model/extension/registry/` | A throw-away test package that declares an entry point is found without changing the engine; a name asked for and not installed gives an error that names it and lists the installed ones |
| T0.08 Logging and error messages | The logging set-up (stderr, a level chosen by an environment variable), the `SE` exception bases and the message shape of the coding rules, errors that say what to do (REQ-T09-06) | `src/hscaffold/`, `tests/` | The stdout of a command is identical at every log level (REQ-T01-04); an error exits non-zero with a message that holds a cause and an action; no log line holds a value typed by the user as a secret |

### <a id="s03"></a>S03: the terminal kit, a first binary and the documentation base

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T0.09 Terminal kit: theme, prompts, progress bars, plain and non-interactive output | The rich kit of [T9](../../../03-technical/t09-terminal-experience/README.md): a theme, prompts with defaults and help, a summary, progress bars, and the three degraded modes (REQ-T09-01 to REQ-T09-05), and the colour theme and icon set of D32 (REQ-T09-07) | `src/hscaffold/core/terminal/`, `tests/core/terminal/` | In non-interactive mode a prompt raises instead of asking (REQ-T09-02); with no TTY or with `NO_COLOR` set the output holds no escape code (REQ-T09-03); a 40-column terminal wraps without a broken line (REQ-T09-05); the terminal kit holds the theme and the icon set of D32 and [REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), so no command defines its own; snapshot tests of each screen pass in rich and in plain modes (ASCII markers, no colour); the tests pass on the three systems |
| T0.10 First frozen binary built by cx_Freeze on the three operating systems | The cx_Freeze set-up and a CI job that freezes `hscaffold` on each system and runs it ([D17](../../../06-decisions/distribution/d17-install-channels.md), REQ-T10-01) | `packaging/`, `.github/workflows/` | On each runner, the built `hscaffold` run with no Python on its path prints `--version` and exits 0; the build artefact is uploaded by the job; no signing yet ([Q4](../../../07-questions/q4-code-signing-of-the-binaries.md)) |
| T0.11 README skeleton with the logo placeholder, and the MkDocs Material site skeleton | The README in the shape of the source project's with the placeholder of the logo the owner will provide ([D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)), and the MkDocs Material skeleton ([D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)) | `README.md`, `assets/`, `docs/`, `mkdocs.yml` | `README.md` has the sections of the root README of the source project in order and the placeholder logo; `uv run mkdocs build --strict` passes; the site has an empty page per section of the manual |

## <a id="demo"></a>📽️ Demo

An [U07 Adapter contributor](../../../01-users/personas/u07-adapter-contributor.md) shows, on a Windows, a macOS and a Linux machine:

1. **A clean clone.** `uv sync --locked` installs the project; the folders of [Repository layout](../../../03-technical/repository-layout.md) are there, each with its README, and `LICENSE` is Apache-2.0.
2. **The rules hold.** A file with two classes fails `uv run pytest tests/convention -n 2`; removing the second class makes it pass.
3. **CI on three systems.** The pull request of the demo shows three green jobs.
4. **The command.** `uv run hscaffold --version` prints the version, `uv run hscaffold --help` lists the commands.
5. **A bad configuration.** A `harness.yaml` with an unknown language is refused with a message that names the field and says what to do.
6. **The terminal kit.** A progress bar in colour, then the same with `NO_COLOR=1`, then with the output piped to a file: plain text each time.
7. **The binary.** The frozen `hscaffold --version` from the CI artefact, on a machine with no Python.
8. **The bootstrap harness.** `/ticket-plan T1.01` writes the ticket and its plan for approval.

## <a id="exit"></a>🚪 Exit criteria

**Repository and rules**

- [x] The layout of [Repository layout](../../../03-technical/repository-layout.md) exists, with a README in each folder, and `uv sync --locked` passes on the three systems.
- [x] `LICENSE` is the Apache License 2.0 ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)).
- [x] `tests/convention/` fails on each rule of the source project's `AGENT.md` it covers, shown by a broken fixture, and covers a new package with no change.
- [x] CI runs `ruff check`, `ruff format --check`, `mypy` and `pytest` on Windows, macOS and Linux, and a red job blocks the merge.
- [x] The bootstrap harness plans a ticket of P1 for approval ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

**Engine core**

- [x] `hscaffold --version` prints the version on the three systems, and a second run gives the same output.
- [x] `harness.yaml` is validated with clear errors, and no credential can be written to it.
- [x] A third-party test package is found by the registry with no change to the engine.
- [x] Logs go to stderr and stdout does not change with the log level.

**Terminal and packaging**

- [x] The kit asks nothing in non-interactive mode, prints no escape code without a TTY or with `NO_COLOR`, and wraps on 40 columns, on the three systems.
- [x] The frozen binary prints its version on the three systems with no Python installed.

**Documentation**

- [x] The README has the shape of the source project's root README with the logo placeholder, and the MkDocs Material skeleton builds.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** none: P0 is the first phase. It starts from the specifications of `docs/specs/` and from the source project's `AGENT.md` and harness, which it copies and adapts ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

**Decisions needed:** [D1](../../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D2](../../../06-decisions/vision/d2-python-with-rich-and-typer.md), [D8](../../../06-decisions/vision/d8-apache-2-licence.md), [D17](../../../06-decisions/distribution/d17-install-channels.md), [D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md).

**What P0 hands to the next phases**

| Phase | Takes from P0 |
| --- | --- |
| [🛣️ P1 Managed files and AI coding tools](02-p1-managed-files-and-ai-tools.md) | The package and its command, the `harness.yaml` model, the registry the adapters register in, the terminal kit, the convention tests |
| [🛣️ P2 Language packs and project setup](03-p2-language-packs-and-init.md) | The registry for packs, the model for the wizard's answers, the prompts and progress bars |
| [🛣️ P3 Rules and specifications](04-p3-rules-and-specifications.md) | The convention tests, the bootstrap harness and the README and site skeletons |
| [🛣️ P4 Git hosts, project management and credentials](05-p4-git-hosts-project-management-and-credentials.md) | The registry, the error messages and the CI matrix |
| [🛣️ P9 Distribution, documentation and 1.0](10-p9-distribution-and-documentation.md) | The frozen-binary set-up, the README and the site skeleton |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The copied harness carries assumptions that hold only for the source project ([D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) | P1 tickets fail on paths, names or GitHub settings of the source project | T0.04's done-when plans a ticket of P1 on this repository; anything named after the source project is renamed before S02 |
| A rule of `AGENT.md` works on Linux only (paths, line endings, file locks) | The convention tests pass on one system and fail on another | The tests run on the three systems from T0.03, and a rule that cannot is recorded in the ticket |
| cx_Freeze misses a plugin loaded through entry points | The frozen binary lacks a pack or an adapter the package has | T0.10 freezes with the registry of T0.07 and tests that `--version` and a registry listing work |
| The Python versions CI runs are not chosen ([Q1](../../../07-questions/q1-minimum-python-version.md)) | The matrix of T0.03 may change | Start with the proposed 3.11 and later, and change the one line of the workflow once the owner answers |
| Pydantic is chosen late ([Q8](../../../07-questions/q8-pydantic-in-the-engine.md)) | The `harness.yaml` models of T0.06 are written twice | Closed by [D37](../../../06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): the first dataclass runs of T0.06 and T0.07 were discarded and planned again on Pydantic models |
| Terminals differ on Windows | Colours or widths break in `cmd` or PowerShell | The kit's tests run on the three systems and cover the degraded modes (REQ-T09-04) |

---

⬆️ [Up](README.md) · ➡️ [P1: Managed files and AI coding tools](02-p1-managed-files-and-ai-tools.md)
