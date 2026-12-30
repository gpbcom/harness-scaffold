<p align="center">
  <h1 align="center">⚙️ <code>hscaffold/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Typer" src="https://img.shields.io/badge/cli-Typer-009688">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The <code>hscaffold</code> package</b> is the <b>engine</b> of Harness-Scaffold, with its first-party language
  packs and adapters, in <b>one installable package</b>. Its packs and adapters register through the same entry points
  a third-party package uses.
</p>

> [!NOTE]
> **Status:** the six layers are built. `hscaffold` runs `upgrade`, `uninstall`, `doctor`, `init`, `interview`, `rule`,
> `credentials`, `hook`, `spec`, `ticket`, `board` and `adopt` (its scan, with `--scan-only`). A ticket runs in waves, is reviewed and explained, then waits for the person's
> code review: `ticket run` commits and pushes nothing. `board` holds the branch verdicts and the prune (`board branches`, `board prune`), the rest of P6 is to
> come. The module `adoption` holds the scan (T7.01), its extraction and installation are to come, the module `qa` holds no code yet, and the GitLab project-management adapter is to come.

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

`hscaffold` is the one Python package of the repository, `src/hscaffold/`. It holds the engine, the packs that know a
language, and the adapters that talk to a Git host, a project manager or an AI tool, laid out as in the
[repository layout](../../docs/specs/03-technical/repository-layout.md). It is built by
[`pyproject.toml`](../../pyproject.toml), which declares the console script and the entry points, and tested from
[`tests/`](../../tests), which mirrors its folders. The package's own `__init__.py` is empty.

### The layers

Six folders, one layer each ([D54](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
**A layer imports only itself and the layers below it.**

| Layer | Folder | Holds | README |
| --- | --- | --- | --- |
| 6 | `command/` | The command line: one Typer class per command, with no logic | [command](command/README.md) |
| 5 | `module/` | The features: setup, lifecycle, rule, spec, ticket, and the three still to come | [module](module/README.md) |
| 4 | `engine/` | What writes the managed files and what runs the agents | [engine](engine/README.md) |
| 3 | `extension/` | The packs, the adapters, the provider catalogue and the registry | [extension](extension/README.md) |
| 2 | `core/` | The foundations: configuration, credentials, exceptions, files, Git, runnables, terminal | [core](core/README.md) |
| 1 | `model/` | The Pydantic models, with their enums and exceptions | [model](model/README.md) |

Which layer imports which today:

| From | `module` | `engine` | `extension` | `core` | `model` |
| --- | --- | --- | --- | --- | --- |
| `command` | yes | no | yes | yes | yes |
| `module` | itself | yes | yes | yes | yes |
| `engine` | no | itself | yes | yes | yes |
| `extension` | no | no | itself | yes | yes |
| `core` | no | no | no | itself | yes |
| `model` | no | no | no | `core.exception` only | itself |

- **`model/` imports only `core.exception`**, and never logs ([D37](../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md)).
- **No top-level folder is added.** The `layer-imports` convention test
  ([`tests/convention/scanner/layout/layer_import.py`](../../tests/convention/scanner/layout/layer_import.py)) holds the
  order `model`, `core`, `extension`, `engine`, `module`, `command`, and refuses a layer that imports upwards or a new
  folder.
- **Inside `module/`, a module may import another**, as the sideways table of [`module/`](module/README.md) lists.
- **Inside `extension/`, a pack or an adapter never imports another** (`pack-adapter-imports`).

### The plug-ins

`pyproject.toml` registers the first-party parts in four entry-point groups, the way a third-party package does.

| Group | Names |
| --- | --- |
| `hscaffold.language_packs` | `python`, `typescript` |
| `hscaffold.git_hosts` | `github`, `bitbucket`, `gitlab`, `plain` |
| `hscaffold.pm_tools` | `none`, `jira`, `linear`, `shortcut`, `notion`, `github-projects`, `trello` |
| `hscaffold.ai_tools` | `claude-code`, `codex`, `gemini`, `cursor`, `antigravity` |

The console script is `hscaffold = "hscaffold.command.hscaffold:HscaffoldCommand.main"`.

| Delivers | Specification |
| --- | --- |
| One installable package with one console script | [REQ-T01-01](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md) |
| Packs and adapters that register through entry points, as third-party ones do | [REQ-T01-05](../../docs/specs/03-technical/t01-engine-core/README.md) |

## 💼 Business logic

- **One package to install and to update.** A company runs one `hscaffold` command on every machine and in CI, with
  no second package to keep in step
  ([REQ-T01-01](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md)).
- **Packs and adapters are replaceable.** A first-party pack or adapter uses the same plug-in interface as a third-party
  one, so a company can add its own without changing the engine.
- **The command line is one contract.** Standard output and exit codes are what scripts rely on
  ([I-T01-01](../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)).
- **Team settings survive an upgrade.** The MCP files and the settings files of the AI coding tools are merged key by key,
  JSON and TOML alike: the harness writes its own keys, and a team's servers, keys and comments stay
  ([REQ-T07-11](../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)).
- **An MCP server is checked before it is written.** The package runner, the environment references and the field names
  of each entry are checked against the `mcp-check` section, so that a secret never reaches a file
  ([REQ-T13-14](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md)).
- **Each layer can be tested alone.** A lower layer knows nothing of the one above it.

### Runtime dependencies

The package depends at run time on the libraries of [`pyproject.toml`](../../pyproject.toml), among them `tomlkit`
(`>=0.15.3`), which reads and writes the TOML settings files key by key without losing their comments. Its licence is
checked against the allow-list of [NFR-LIC-02](../../docs/specs/05-non-functional/licences-of-dependencies.md) by the
licence job, as for every other dependency.

## ⚙️ How it works

```mermaid
flowchart TD
    CLI["hscaffold console script"] --> CMD["command/: HscaffoldCommand and its ten commands"]
    CMD --> MOD["module/: the feature flows"]
    MOD --> ENG["engine/: managed files, orchestrator"]
    MOD --> EXT["extension/: packs, adapters, registry"]
    ENG --> EXT
    EXT --> COR["core/: config, credential, file, git, terminal"]
    ENG --> COR
    MOD --> COR
    COR --> MDL["model/: the Pydantic models"]
    EXT --> MDL
```

One command, `hscaffold upgrade`, crosses the layers in this order.

1. **The console script runs.** `HscaffoldCommand.main` builds the Typer application, which registers `UpgradeCommand`,
   `UninstallCommand`, `DoctorCommand`, `InitCommand`, `InterviewCommand`, `RuleCommand`, `CredentialsCommand`,
   `HookCommand`, `SpecCommand` and `TicketCommand`. It sets up the logs and runs the application under the error guard
   of [`core/terminal/`](core/terminal/README.md), which turns an `SEException` into its exit code
   ([`core/exception/`](core/exception/README.md)).
2. **The command hands over.** `UpgradeCommand.upgrade` builds the `Upgrade` flow of `module/lifecycle/` and calls it. It
   holds no logic, then leaves with the exit code.
3. **The module reads the project.** `LifecycleFlow` reads `harness.yaml` with `HarnessConfigFile` of
   [`core/config/`](core/config/README.md), validated by the models of `model/core/config/`.
4. **The module asks the extension.** `AdapterLookup` of [`extension/adapter/lookup/`](extension/adapter/README.md) gives
   the adapters of the AI tools the project chose, found by the [`Registry`](extension/registry/README.md) in the entry
   points.
5. **The module renders.** `ScopeRender` asks each adapter for its files and has `TemplateRenderer` and `OverrideFolder` of
   [`engine/managed/`](engine/managed/README.md) render them.
6. **The module compares and asks.** `UpgradeDiff` compares the render with the manifest, and the prompts of
   [`core/terminal/`](core/terminal/README.md) ask what to do with each drifted file.
7. **The engine writes.** `Generation.generate` writes the batch and then the manifest.

## 🕸️ Code graph


![graphify graph of hscaffold](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of the package, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. The graphs of the layers are in their own READMEs.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold
```

## 📁 Structure

```text
src/hscaffold/
├── .graphify/       # The code graph of this folder, drawn by readmes.py
├── README.md        # This page
├── __init__.py      # Empty: the package has no module-level code
├── conf/            # The engine's data: app.yaml, logger.yaml and the templates
├── command/         # The command line: hscaffold.py and one folder per command group
│   ├── credential/  # credentials
│   ├── lifecycle/   # upgrade, uninstall, doctor
│   ├── rule/        # rule, hook
│   ├── setup/       # init, interview
│   ├── spec/        # spec
│   └── ticket/      # ticket
├── core/            # The foundations
│   ├── config/      # Reading, validating and writing harness.yaml, and reading app.yaml
│   ├── credential/  # Keyring and environment variables
│   ├── exception/   # The three roots of the errors and their exit codes
│   ├── file/        # Text files written atomically, locks, file trees
│   ├── git/         # The Git calls, one AsyncRunnable each
│   ├── runnable/    # Runnable, AsyncRunnable and the generic RunnableFactory
│   └── terminal/    # Output, prompts, progress, logs, errors and the version
├── engine/          # What writes and what runs
│   ├── managed/     # Templates, manifest, overrides and drift
│   └── orchestrator/  # Agent runs, task graph, worktrees, hand-offs, limits and progress
├── extension/       # What can be plugged in
│   ├── adapter/     # The Git, project-management and AI tool adapters
│   ├── catalog/     # The providers, their models and their tiers
│   ├── pack/        # The language packs: python and typescript
│   └── registry/    # Discovery of packs and adapters through entry points
├── model/           # The Pydantic models, in the folders of the code that uses them
└── module/          # The features: setup, lifecycle, rule, spec, ticket, board in part; adoption (scan built), qa to come
```

## 🚀 Usage

After `uv sync`, from the repository root:

```bash
uv run hscaffold --help
uv run hscaffold doctor
uv run hscaffold upgrade
```

`hscaffold doctor` reports the capture drivers of the Capture section, each with its interface version, and whether it
passed the contract suite. A project with a graphical interface needs the optional extra `harness-scaffold[gui]`
(`pipx install 'harness-scaffold[gui]'`), which installs Playwright, the default driver ([capture interface](../../docs/technical/interfaces/capture.md)).

## ✅ Testing

```bash
uv run pytest tests/command tests/core tests/extension tests/engine tests/module -n 2
uv run pytest tests/convention -n 2
```

The tests of the package mirror its folders under [`tests/`](../../tests). `tests/convention/` holds the rules of
`AGENT.md`, among them `layer-imports`.

## 📖 Related documentation

- [Repository layout](../../docs/specs/03-technical/repository-layout.md), which gives the tree of the package.
- [t01-engine-core](../../docs/specs/03-technical/t01-engine-core/README.md), the engine's technical capability.
- [D54, the engine's code in layers](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).
- [D2, Python with Rich and Typer](../../docs/specs/06-decisions/vision/d2-python-with-rich-and-typer.md) and
  [D16, the names Harness-Scaffold and hscaffold](../../docs/specs/06-decisions/vision/d16-name-harness-scaffold-and-hscaffold.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the SimpleERP ticket harness · Apache-2.0</sub></p>
