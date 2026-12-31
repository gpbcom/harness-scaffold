<p align="center">
  <h1 align="center">🧪 <code>tests/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Parallel: xdist" src="https://img.shields.io/badge/parallel-pytest--xdist-555">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The tests</b> of <b>Harness-Scaffold</b>: thousands of tests in over a thousand Python files. Most mirror
  <code>src/hscaffold/</code> folder by folder. The rest check the repository's own rules (<code>convention/</code>),
  the contract every adapter and pack passes, the workflow pack suite included (<code>contract/</code>), the product run as a user runs it
  (<code>e2e/</code>), the layout and the documentation site (<code>layout/</code>), the frozen binary
  (<code>packaging/</code>), and the bootstrap harness that builds the engine (<code>harness/</code>, <code>ci/</code>).
</p>

> [!NOTE]
> **Status:** every folder below exists and runs in CI. The bootstrap harness tests (`harness/`, `ci/`) are removed
> with the harness once P5 is done. This page covers folders to two levels or more, not file by file: a folder's own
> README, when it has one, covers its files.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The tests are specified in [repository-layout](../docs/specs/03-technical/repository-layout.md) and the rules of
[`AGENT.md`](../AGENT.md) ("Tests"). They are the only thing that proves the engine does what its
[specifications](../docs/specs/README.md) say, so a ticket is done only when its tests pass in CI
([TKT-6](../docs/harness/rules/tkt-6.md)).

| Top folder | Judges |
| --- | --- |
| [`command/`](#command) | The Typer commands, as the console script runs them |
| [`core/`](#core) | `src/hscaffold/core/`: config, credentials, files, Git, runnables, terminal |
| [`model/`](#model) | `src/hscaffold/model/`: every Pydantic model, enum and exception |
| [`extension/`](#extension) | Packs, adapters, registry, catalogues |
| [`engine/`](#engine) | Managed files and the orchestrator |
| [`module/`](#module) | The user-facing capabilities: setup, lifecycle, specs, tickets, rules |
| [`contract/`](contract/README.md) | One contract per kind of adapter and pack, run on each one, and the pack suite of `ai/pack/`: the shipped workflow packs are neutral, and they run on every headless adapter |
| [`convention/`](convention/README.md) | The rules of `AGENT.md`, as scanners |
| [`e2e/`](e2e/README.md) | 14 | 38 | The product end to end |
| [`layout/`](layout/README.md) | The repository layout and the documentation site |
| [`packaging/`](#packaging) | The frozen binary and the release |
| [`harness/`](#harness) | The bootstrap harness (`.claude/`) |
| [`ci/`](#ci) | The bootstrap harness's CI scripts (`.github/scripts/`) |

## 💼 Business logic

- **A test mirrors its source.** `tests/<layer>/<path>/test_<file>.py` tests `src/hscaffold/<layer>/<path>/<file>.py`.
  A source file with several test classes gets a folder of its name. `enums.py` is mirrored by `test_enums.py`
  (rule `enum-tests`). This keeps a reader one step from the code under test.
- **One class per test file**, named `Test<Subject>`, and no `__init__.py` anywhere in `tests/` (rule `pytest-files`).
  pytest imports by path (`--import-mode=importlib`), so two folders may each hold a `test_enums.py`.
- **Real things, not mocks.** `unittest.mock` is not used. Tests use real temporary folders and real Git repositories,
  recorded HTTP stand-ins on `127.0.0.1`, and shell-script stand-ins for AI tools. A fake is a class in the test folder
  (`stand_in_*.py`, `fake_*.py`, `recording_*.py`), not a patch.
- **Async code runs through `asyncio.run`.** There is no async test and no pytest-asyncio (rule `async-test`).
- **A broken environment skips, a broken product fails.** A test that needs `git`, `uv`, `pnpm`, a pseudo-terminal or a
  POSIX shell skips with its reason when it is missing, except where the CI sets a variable that turns the skip into a
  failure (`CI` for the generated Python project).
- **The tests are themselves checked by the conventions** (`tests/convention/`), but the bootstrap harness's tests
  (`harness/`, `ci/`) are left out of mypy and of several rules, since they were copied from SimpleERP (D34).

## ⚙️ How it works

```mermaid
flowchart TD
    cfg[pyproject.toml: testpaths, pythonpath, addopts] --> run[pytest -n 2]
    run --> unit[command, core, model, extension, engine, module: mirror src/hscaffold]
    run --> cross[contract, e2e, convention, layout, packaging]
    run --> boot[harness, ci: bootstrap harness]
    unit --> fix[conftest.py and helpers.py of the folder]
    cross --> fix
    fix --> tmp[(tmp_path, local repositories, loopback stand-ins)]
```

### Configuration

All of it is in `[tool.pytest.ini_options]` of [`pyproject.toml`](../pyproject.toml):

- `testpaths = ["tests"]`.
- `pythonpath = [".", ".claude/scripts", ".github/scripts"]`: the repository root (so `from tests.x import y` works),
  and the bootstrap harness and its CI scripts, which `harness/` and `ci/` import.
- `addopts = "--strict-markers --timeout=300 --import-mode=importlib"`. `--strict-markers` means a marker must be a
  built-in or a plugin one: the suite uses only `parametrize` (by far the most used), `skipif`, `skip`, `usefixtures`,
  `xfail`, and `timeout`. A test needing more than 300 seconds sets `@pytest.mark.timeout(...)` (the generated Python
  project 900, the generated TypeScript and mixed projects 1,800, and four terminal prompt tests 10).
- There is no `asyncio_mode`: no test is a coroutine.

`pytest-xdist` is in the `dev` group. Run with `-n 2` (two workers), as CI does. Two suites must not run in parallel and
set `-p no:xdist` in CI: the real keyring round trip (`core/credential/real/keyring`) and the generated TypeScript
projects (`extension/pack/typescript/generated/project`), which share a port.

### Fixtures and helpers

There is no conftest at the root of `tests/`: each fixture lives next to the tests that use it, in the `conftest.py` of a folder.
Shared plain helpers are `helpers.py` files or named helper classes, imported by their
full path (`from tests.module.lifecycle.fixed_lookup import FixedLookup`). Scripts that tests run as child processes
load their helpers by path, so they are not moved.

| Where | What it gives |
| --- | --- |
| `core/git/conftest.py`, `engine/orchestrator/conftest.py` | `sample_repository`: a real Git repository with commits (class in `core/git/sample_repository.py`) |
| `core/terminal/**/conftest.py` | Consoles (`rich_console`, `no_color_console`, `piped_console`), a `terminal` stand-in with scripted input, clocks for progress |
| `engine/managed/**/conftest.py` | Scopes, override folders, template configs |
| `engine/orchestrator/run/agent/conftest.py` | Shell-script stand-ins for an AI tool (done, blocked, no status, silent, sleeping, a grandchild) |
| `extension/adapter/**/conftest.py` | A `HarnessConfig` for a host or tool, a token in the environment, recorded servers |
| `module/**/conftest.py` | Project and home folders, `ScopeRoots`, a rendered project, a config written to disk |
| `contract/**/conftest.py` | Parametrise `adapter_class` or `pack_class` over the fakes and the registry (see its README) |
| `e2e/**/conftest.py` | The `hscaffold` console script, a pseudo-terminal session (see its README) |

### Skips and platform

Each row is a `skipif`, a `pytest.skip` or a fixture that skips, read from the test.

| Condition | What is skipped, and why |
| --- | --- |
| `git` not on the PATH | The tests marked `needs_git` or `GIT_REQUIRED` in `module/setup/generation`, `module/setup/init` (launch, replay, resume) and `module/rule/hook/check`; every test of `module/setup/init/init` and of `e2e/replay` (an autouse fixture); the tests of `e2e/generation` that call `require("git")`. They run real Git repositories |
| `uv` not on the PATH | `extension/pack/python/hook` (needs `uv` and `ruff`); the lock-file tests of `harness/ticket_tree/branch_rebuild`, `finish_locks` and `finish_rebuild`; every test of `e2e/init` |
| `pnpm` not on the PATH | `extension/pack/typescript/hook`, one lock-file test of `harness/ticket_tree/finish_locks`. The first also skips when `prettier` cannot be installed in the project |
| Any other program of a generated project missing | `extension/pack/several/pack/test_mixed_project.py` skips; `extension/pack/python/test_generated_project.py` skips too, but **fails when `CI` is set**, so a missing tool cannot hide in CI; `e2e/generation` skips through `require()` |
| `HSCAFFOLD_NODE_PROJECTS` not `1` | `extension/pack/typescript/generated/project` and `module/ticket/done/check/project/test_typescript.py`, which build real Node projects. When it is `1`, a missing `node`, `npm`, `npx` or `pnpm` is a failure. The `typescript-pack` job sets it |
| `HSCAFFOLD_REAL_KEYRING` not `1` | `core/credential/real/keyring`, which writes to the operating system's keyring. The `keyring` job sets it |
| `HSCAFFOLD_FROZEN_BUILD` unset | The frozen-binary test in `packaging/freeze`, which needs the built executable. The `freeze` job sets it to `build/freeze` |
| Windows (`sys.platform == "win32"`) | A test whose stand-in is a shell script or POSIX-only: one in `extension/adapter/ai/claude/claude`, two in `extension/adapter/ai/antigravity`, one in `core/git/command` (a hung Git), `module/setup/check/machine/probe`, the fake Git of `module/setup/generation/repository/test_init.py`; one symbolic-link test each in `core/file/tree` and `extension/registry/source` (Git for Windows writes a link as plain text); the real pseudo-terminal test of `core/terminal/output/mode`. `e2e/init` is left out of the collection by `tests/e2e/conftest.py` |
| Not Linux (macOS included) | `e2e/init` (every test), one pseudo-terminal test of `module/setup/command`; the `/proc` reader test of `harness/progress/live` skips where `/proc/self/stat` is absent |
| Running as root, or on Windows | The two `NOT_ROOT` tests of `module/setup/check/machine`, which need a user who can be refused write access; `extension/registry/source/store/test_digest.py` skips its unreadable-file test when `chmod 0` leaves the file readable (as it does for root) |
| Not able to make a symbolic link | `engine/managed/override/override/test_read.py` skips when `os.symlink` raises `OSError` |
| `ssh-keygen` missing | The signed-tag tests that use `LocalSource.tag()` in `extension/registry/source` |
| `numpy` not in `uv`'s cache | The environment test of `harness/docs/drawer`, which cannot download it offline |
| No fallback socket pair in the standard library | One test of `contract/git/host/plain/test_offline.py` |
| An adapter other than Cursor | `test_cursor_gives_none_for_every_level` of `contract/ai/catalog/test_reasoning.py` is a parametrised case that skips for every adapter but Cursor |

The stand-ins of `command/ticket`, `contract/ai` and `extension/adapter/ai` write a `.cmd` launcher on Windows instead of
a shell script, so those suites run there. `packaging/freeze` adds `.exe` to the executable name on Windows.

Other environment variables the tests read or set: `HSCAFFOLD_UPDATE_SNAPSHOTS=1` rewrites the screen snapshots of
`core/terminal/screen/snapshots/`, and the tokens `HSCAFFOLD_GITHUB_TOKEN`, `_GITLAB_`, `_BITBUCKET_`, `_JIRA_`,
`_LINEAR_`, `_NOTION_`, `_SHORTCUT_` and `_TRELLO_` are set by the adapter fixtures, never read from the real
environment.

### Where the tests run in CI

[`ci.yml`](../.github/workflows/README.md) runs two sets. The **`checks`** job runs every folder but `harness/` and
`ci/`, in three shards side by side (`pytest -n 2 <the shard's folders>`), on Python 3.11, and on macOS, Windows and
Python 3.14 when the scope says so: a new test folder is added to one shard of `ci.yml`. The **`harness`** job runs `pytest -n 2 tests/harness tests/ci` on Linux with Python 3.13. The
`typescript-pack`, `keyring` and `freeze` jobs run their folders again with their variables set.

## 🕸️ Code graph

> No code graph: one picture of over a thousand test files would be unreadable. Each folder with its own README has its own graph.

## 📁 Structure

```text
tests/
├── README.md        # This page
├── command/         # src/hscaffold/command/
├── core/            # src/hscaffold/core/
├── model/           # src/hscaffold/model/
├── extension/       # src/hscaffold/extension/
├── engine/          # src/hscaffold/engine/
├── module/          # src/hscaffold/module/
├── contract/        # One contract per kind of adapter and pack, the pack suite included (own README)
├── convention/      # The rules of AGENT.md as scanners, with broken fixtures (own README)
├── e2e/             # The product end to end (own README)
├── layout/          # The repository layout and the documentation site (own README)
├── packaging/       # The frozen binary
├── harness/         # The bootstrap harness (.claude/), removed after P5
└── ci/              # The bootstrap harness's CI scripts (.github/scripts/)
```

Each section below lists the folders to the depth that says something.

### `command/`

Tests of `src/hscaffold/command/`. They call each command class through Typer's test runner or run the console script as
a child process, with a temporary project.

| Folder | Proves |
| --- | --- |
| `command/` (its own test files) | The distribution declares exactly one console script, `hscaffold.command.hscaffold:HscaffoldCommand.main`, and `--version` prints the name and version only (`test_console_script.py`); the root Typer application, its help and its version (`test_hscaffold.py`); stdout is the same bytes at every log level and stderr gets the logs (`test_log_levels.py`); a second run gives the same output and leaves the folder as it was (`test_second_run.py`) |
| `command/credential/` | The credentials command: `set` stores the token in the keyring under the `hscaffold` service and never echoes it, `show` masks it and names its source, `remove` twice exits 0 |
| `command/lifecycle/` | What the `doctor`, `upgrade` and `uninstall` commands share: the base class, the callback bound to the command's name, the registration with its help, and the roots (the current and the home folder). What each command does is tested in `module/lifecycle/command/` |
| `command/rule/` | The `rule` group (`new`, `enforce`, `check`: a new rule writes its index entry and page) and the `hook` command (`list` prints both hooks) |
| `command/spec/` | `spec init` (`--yes` writes the root README, a second run changes nothing), `spec new` (the next ID, batches, refusals exit 2), `spec check` (exit 0, 1 or 2) and the group's help |
| `command/ticket/` | The `ticket` group: `open` writes the ticket and links the items its row names, `plan` writes the plan awaiting approval, `run` on an unapproved plan fails and creates nothing. A stand-in Claude Code is in `conftest.py` (`stand_in_claude`, `project`, `invoke`, `snapshot`) |

### `core/`

Tests of `src/hscaffold/core/`. No network. Git is real.

| Folder | Proves |
| --- | --- |
| `core/config/` | `HarnessConfigFile` (`test_harness_config_file.py`): `read` and `validate` with the path, field and value named in each refusal; `read_data` returns a partial file unvalidated; `dump` and `write` give the same bytes twice, in field order, UTF-8 with line feeds; `write_keys` merges dotted keys into an existing file, keeping its other keys and their order, and writes nothing twice; a credential is refused by `dump`, `write` and `write_keys` and never logged (`sample_section.py` and `token_section.py` are fixtures) |
| `core/credential/` | `CredentialStore`: environment first, then the keyring, never a file; `harness/file/` refuses a token in `harness.yaml`; `leak/` shows a token never reaches a log, answer or error; `keyring/` holds a refusing and a stand-in keyring; `real/keyring/` runs the real round trip and the CI job's own wiring (needs `HSCAFFOLD_REAL_KEYRING=1`) |
| `core/exception/` | The root exceptions and the catalogue of every exception |
| `core/file/` | `lock/` (a lock file with its holder text, a second lock timing out and naming the holder, its errors), `text/` (normalise line ends and the byte order mark, write UTF-8, digest, `replace` that keeps the mtime when the bytes are equal, `replace-all` that puts every file back when one fails), `tree/` (remove a folder with what it holds, read-only files included, and copy a link) |
| `core/git/` | `command/` (a Git command is an `AsyncRunnable` that keeps the exit code and the output, kills a hung Git on a timeout, and its factory), `process/` (`call` returns stdout, a non-zero exit raises a Git failure naming the sub-command), `exception/` (the Git errors) |
| `core/runnable/` | `Runnable` and `AsyncRunnable` lifecycles (`initialize`, `run`, `close`), and the factory, with recording runnables |
| `core/terminal/` | `error/` (error report), `exception/`, `log/` (secret mask, log set-up), `output/` (console, mode probe, themes, summary table, wrapping; `theme/test_ownership.py` scans that nothing outside the terminal package owns a colour, an icon or a Rich import), `progress/` (the step tracker, plain output, and the report of agent lines), `prompt/` (text, confirm, choice, multiple choice), `screen/` (stored screens, plain and rich, at widths 40, 79 and 120: each matches its snapshot byte for byte, no line is wider than the terminal), `version/` (the installed distribution, its version, and a `--version` flag that writes the name and version once and stops) |

### `model/`

One folder per model, mirroring `src/hscaffold/model/`. Most models have a `Test<Model>` class with the six tests of
`AGENT.md` (defaults, a full valid construction, `None` becoming the default, bad values rejected, unknown keys
rejected, a round trip), plus a `test_enums.py` per `enums.py` and a test per exception file. No network and no Git.

| Folder | Proves |
| --- | --- |
| `model/core/` (`config/`, `credential/`, `file/`) | Every section of `harness.yaml` (project, languages, AI tools, Git, project management, modules, rules, orchestrator), the credential token, the file template |
| `model/engine/managed/` | Manifest and entries, managed files, drift findings and reports, file merges and hunks, overrides, pack ownership, safety scan findings, patterns and questions, rendered files |
| `model/engine/orchestrator/` | Credit budget, grant, hold, policy, share and wait (`limit/`); fixed command results, the task graph, the journal, and the progress report with its agent, machine and run snapshots (`run/`); hand-off, integration results and refusals (`worktree/`) |
| `model/extension/` | Adapter descriptions, capabilities and lacks, file specs, headless commands (`adapter/`); pack descriptions, hooks, rules, skeleton, toolchain, CI steps (`pack/`); registry entries, contract, and the source models: lock, manifest, pin, preview, range and vendor (`registry/`); provider catalogue entries and settings (`catalog/`) |
| `model/module/` | Lifecycle (file change, doctor check, diagnostic, roots, preview), rule (definition, enforcer with its command, outcome and pattern, entry, example, finding, gap change, hook decision and event, page, registry, rendering, report, scope), setup (check result, interview answer, catalogue, coverage, fragment, record, topic and question, language choice, state, step, summary and its clash, wizard answers), spec (check finding, id, kind, page request, template), ticket (draft, plan answer, row) |

### `extension/`

Tests of `src/hscaffold/extension/`. The recorded servers listen on `127.0.0.1` only, and no test reaches a real service.

| Folder | Proves |
| --- | --- |
| `extension/adapter/ai/` | The `AiToolAdapter` base (`test_tool.py`, `tool/`: the catalogue read once per instance, derived lacks, reasoning settings, folders) and one folder per tool (`claude/`, `codex/`, `cursor/`, `gemini/`, `antigravity/`): its scopes and target paths, the files it writes and the surfaces they cover, the headless command line of each tier, its lacks, its output reader, and for most the templates and the generated manifest (Claude also its settings: allow and deny entries, upgrade keeping the team's keys). `registration/` checks that the registry lists each tool, `version/` the version probe (the first non-empty line of stdout) |
| `extension/adapter/git/` | `test_host.py` (the operations of the Git host base, in order) and `test_push.py` (a pushed branch exists on the remote with its upstream set); `github/` (client: pages followed, GraphQL errors, failures, enterprise site, bearer token; adapter: repository access, branches, protection, reserved operations, pull requests, checks, labels, automerge), `gitlab/` (client, adapter and the readers of accounts, jobs, protection and requests), `plain/` (a local repository, its remote). Bitbucket only through the contract suite |
| `extension/adapter/pm/` | `test_project_tool.py` (the operations of the project tool base, in order); `jira/`, `linear/`, `notion/`, `shortcut/` and `trello/`: each one's client and the readers of its answers (Jira and Shortcut clients against `scripted_server.py`), and for Trello also the adapter's assignees, credentials, items, links and moves; `none/` (no tool, no capability). The GitHub project board only through the contract suite |
| `extension/adapter/http/` | The shared `HttpClient`, against `scripted_server.py`: the token is read once and every request counted, a missing token is refused before any request, a rate limit is retried then ends, the wait is bounded, a closed port or a cut answer is unreachable, an empty answer is `None` and non-JSON is refused, and neither the token nor the address is logged |
| `extension/adapter/lookup/` | Finding an adapter by name, for a Git host, a project tool and an AI tool |
| `extension/catalog/provider/` | The provider catalogue file |
| `extension/pack/` | `test_pack.py` (the operations of the pack interface, in order) and `test_language_name.py`; `python/` (skeleton, commands per toolchain, description, hooks, the rules, each failing on its broken fixture, and a generated project that runs `uv`, `ruff`, `mypy` and `pytest`); `typescript/` (skeleton, toolchains `default`, `npm` and `jest`, hooks, rules, ESLint, Prettier and `tsconfig` settings, the declaration scanner, and generated projects run with `pnpm` or `npm`); `several/` (a pack claiming another's file is refused, no pack imports another, a mixed project) |
| `extension/registry/` | The registry (the four kinds listed, entry points found with their package and version, the first-party name list, the contract version, a throw-away package listed with no engine change), and `source/` (pack manifest and its vendor refusal, lock file, a repository's exact version tags and signed tags, the store's digest, a local source) |

### `engine/`

Tests of `src/hscaffold/engine/`.

| Folder | Proves |
| --- | --- |
| `engine/managed/drift/` | Drift between the manifest and the files on disk: a file edited by hand is drifted and a file planted by hand in a managed folder is named; the report prints its fix |
| `engine/managed/exception/` | Generation, manifest, settings and template errors |
| `engine/managed/file/` | `.gitignore` handling, the manifest file, settings merge, report and upgrade, the template renderer |
| `engine/managed/generation/` | The generation of managed files, the pack claim, and the safety scan (patterns, question, shipped list) |
| `engine/managed/override/` | The override folder: read, parse (the header in the comment form of the file type), the `replace`, `extend` and three-way modes, structured merges of JSON, text merges, and the merge of distant changes into hunks |
| `engine/orchestrator/limit/` | The limit gate (free slots up to the agent maximum), the credit ledger and its check (tries, rate limits shared by sessions, against `StandInProvider`), the machine meter (CPU and memory), and the throttle of starts (`throttle/`: the cap of starts per minute, the hold while a provider is held, the release of a slot) |
| `engine/orchestrator/run/` | Running an agent (the request and its tier per agent kind, a run through a stand-in AI tool), fixed commands (exit code to status), the task graph (refusals, tests first, waves), the journal (recorder, state file, resume, plan digest), the progress reporter, the scratch files of a run (`scratch/`), and the throttle of an agent (`agent/agent/`) |
| `engine/orchestrator/worktree/` | Worktree folders, the Git guard and the hand-off |
| `engine/orchestrator/` | `ToolNeutrality`: the orchestrator names no tool |

### `module/`

Tests of `src/hscaffold/module/`, one folder per capability. They use real folders and real Git, and
`asyncio.run` for coroutines.

| Folder | Proves |
| --- | --- |
| `module/setup/` | The F1 setup: `check/` (credential scan, folder, machine probe, verification), `command/` (init, init from a config, interview), `generation/` (the step sequence in the use case's order, pack set, repository init, step runs, the state file `setup.json`), `init/` (launch, replay of a file without a question, resume after a killed run, summary, refusals), `interview/` (answers and their recorder, catalogue and coverage, modes `report`, `resume` and `revisit`, questions, the interview skill install), `wizard/` (the welcome, the machine check and each step: project, language, Git host, management), and `scripted_runner.py` with `scripted/run.py`, which run an interview from a file |
| `module/lifecycle/` | F3: backup, doctor (health, problems, scopes, Git access and host), uninstall (confirmation, refusals, removal), upgrade (diff, preview, render, three-way merge), their commands and errors |
| `module/rule/` | F7: rule check and gap check, enforcers (judge, proof, command run), hooks (check, format, set), the rule index and page files, rule render |
| `module/spec/` | F4: spec check (sections, navigation, flowcharts, ids, links, and a thousand pages in under 15 seconds), folder init, render and scan, page creation (slugs, batches, concurrent runs, refusals), the id allocator and record, the kind catalogue, navigation, templates, the spec tree |
| `module/ticket/` | F5: opening, the plan (approval gate, arrangement, view, planner facts), progress, the agent, and the done check's lock (`done/check/lock/`) |
| `module/lifecycle/echo.py`, `fixed_lookup.py`, `tty.py` | Shared stand-ins for the lifecycle tests: an adapter, a lookup, a terminal probe |

### `packaging/`

`packaging/freeze/` checks the cx_Freeze group and its CI job (`test_group.py`, `test_job.py`), the registry listing
that the frozen binary uses (`test_registry_listing_entry.py`), and the binary itself (its frozen-binary test: no Python
on the PATH, `--version`, `--help`, the frozen registry equals the Python one, the listing leaves the working folder
empty). The last needs `HSCAFFOLD_FROZEN_BUILD` and runs in the `freeze` job only.

`packaging/release/` checks the project version (`test_version.py`): it is a final `MAJOR.MINOR.PATCH` version, at least
1.0.0, the tag `v<version>` is one the release pipeline publishes (`packaging/release/plan.py`), and `uv.lock` and the
installed `harness-scaffold` package both carry that version. The other files of the folder check the release plan,
its assets, its push and its summary.

### `harness/`

The tests of the bootstrap harness, `.claude/` (`bootstrap_harness` in `.claude/scripts/`), copied from SimpleERP and
adapted (D34). It is removed with the harness once P5 is done. Python 3.13 and Linux are required. No mock: each test
makes a temporary Git repository (many files use Git) and runs the script as a child process or imports its
classes. A folder is named after the script or area it tests.

| Group | Folders |
| --- | --- |
| Tickets and the plan | `tickets/` (claims, file lock, start rule, sync, prune, clean-up), `ticket_tree/` (tracking, following develop, finish with its rebuild, locks, trailers and documents, refresh, fixups, branch rebuild, adopting handed-off files), `ticket_refs/`, `check_ticket/`, `check_plan/` (answers, approvals, pages, interfaces, screens, shared files), `plan/`, `plan_paths/`, `planner_facts/`, `work_contract/`, `roadmap_gantt/` |
| Gates and checks | `checks/` (the gates: derived files, failures, gaps, LFS, load, moves, origin, pre-push, runs, verdicts), `check_touched/`, `check_runs/`, `verification/`, `weakening/` (a test weakened by a skip, an `xfail` or a removed assert is found), `signals/` (what a front-end change must show), `repair/` (a hand-off that removes the failing assertion or adds a skip marker is refused; repair cycles) |
| Hooks and guards | `format_edited/`, `tidy_staged/`, `guard_ownership/`, `guard_role/`, `gitflow/` (branch and push hooks), `throttle/` (the API throttle), `ci_mode/`, `roles/` |
| Workers and the team | `worker_checks/`, `worker_contract/`, `worker_handoff/`, `worker_handoff_evidence/`, `worker_record/`, `worker_worktrees/`, `team_integration/` |
| Reports | `progress/` (live, records, report, transcripts), `efficiency/` (its `parsing/` folder finds the sections of a report by their words), `phase_reports/`, `lessons/`, `statusline/` |
| Documents and icons | `markdown/` (a heading is read by its words, whatever its icon), `icons/` (the one icon list of every generated document, its page restyler, the icon check, the `icons.py` command and the ticket templates, REQ-T07-09 and D53) |
| GitHub | `board/` (moves, sync, refresh, the develop reference, unblocking repair), `branches/`, `sync_branches/`, `publish/` |
| Wiring and docs | `wiring/` (agent definitions, enforcement registry, settings, workflows), `workflows/` (batched steps, a review that continues, the run gate and integration, plan facts and interfaces, offender routing, scripted event rows), `rules/` (the rule index budget and links), `command_skills/` (one skill per command), `commands/` and `json_types/`, `docs/` (README manifests, sources, graphs), `specs/`, `layout/` (derived and mergeable files) |

### `ci/`

Tests of `.github/scripts/bootstrap_ci/`: `close_done/` (closing issues, epics, phases and milestones after a merge),
`release/` (the `automerge.yml` flow for a release and a ticket), `workflows/` (the `scope` job of `ci.yml`, the `rules`
job of `gitflow.yml`, time limits and runners), `gitignore/` (test reports and VS Code settings). See the
[workflows README](../.github/workflows/README.md).

### The folders with their own README

[`contract/`](contract/README.md), [`convention/`](convention/README.md), [`e2e/`](e2e/README.md) and
[`layout/`](layout/README.md).

## 🚀 Usage

```bash
uv sync
uv run pytest tests/<folder> -n 2        # one folder, as AGENT.md asks: one folder at a time
uv run pytest tests/core/git/command/test_command.py -n 2
uv run pytest tests/harness tests/ci -n 2   # the bootstrap harness, on Python 3.13
uv run pytest -n 2 --ignore=tests/harness --ignore=tests/ci   # everything the checks job runs
```

To run a suite that is off by default:

```bash
HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/extension/pack/typescript/generated/project tests/module/ticket/done/check/project/test_typescript.py -p no:xdist
HSCAFFOLD_REAL_KEYRING=1 uv run pytest tests/core/credential/real/keyring -p no:xdist
HSCAFFOLD_UPDATE_SNAPSHOTS=1 uv run pytest tests/core/terminal/screen   # rewrites the stored screens
```

## ✅ Testing

The tests are the checks. Alongside them CI runs `ruff check .`, `ruff format --check .` and
`mypy src tests --exclude "^tests/(harness|ci)/"`. Format only the files you edited, never a whole folder.

## 📖 Related documentation

- [Repository layout](../docs/specs/03-technical/repository-layout.md), which fixes the folders the tests mirror.
- [`AGENT.md`](../AGENT.md), "Tests", and the [convention tests](convention/README.md) that enforce its rules.
- [The workflows](../.github/workflows/README.md) that run these tests.
- [`src/hscaffold/`](../src/hscaffold/README.md), the code under test.

<p align="center"><sub>Part of <a href="../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
