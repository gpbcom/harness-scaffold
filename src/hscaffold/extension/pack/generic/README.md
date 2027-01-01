<p align="center">
  <h1 align="center">🌐 <code>generic/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-blue">
</p>

<p align="center">
  The <b>generic language pack</b> of Harness-Scaffold: it runs the <b>commands the project declares</b> in its
  <code>harness.yaml</code>, whatever the language, and proposes them to <b>adopt</b> from the files of an existing
  project. It knows no language, so it generates <b>no skeleton</b> and <b>no rule</b>.
</p>

> [!NOTE]
> **Status:** the pack is a class of this folder, built on the language pack interface, and it answers the
> operations of that interface: description, recognition, commands, checks, CI steps, the lacks of a declared entry and
> the command proposals of an existing project. The commands `adopt` runs are proposed here, but the `hscaffold adopt`
> command itself comes with a later ticket. The pack is specified in
> [t02-language-packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md), in
> [REQ-T02-06](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md),
> and was built in phase P3 of the [roadmap](../../../../../docs/specs/00-vision/roadmap/README.md).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🔍 Proposals for adopt](#-proposals-for-adopt)
- [📦 Release](#-release)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The generic pack is the language pack of a project whose language has no pack of its own. The engine knows no language:
it asks each pack for its commands through the interface of
[I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
The generic pack answers from the `languages` entry `generic` of `harness.yaml`, and from nothing else
([REQ-T02-06](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md)).
It sits beside the [Python pack](../python/README.md) and the [TypeScript pack](../typescript/README.md), under
[`pack/`](../README.md), and a team may later swap it for a full pack ([D45](../../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)).

| Delivers | Specification |
| --- | --- |
| Any project runs its own format, lint, type-check and test commands | [REQ-T02-06](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md) |
| The commands of an existing project are proposed by `adopt`, each with where it was found | [UC-F2-01](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) |
| Rules in any language and the rule packs | [D45](../../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) |
| The pack interface it implements | [I-T02-01](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |

## 💼 Business logic

- **A team on Go, Rust, Java or Ruby gets the harness at once.** It declares the commands of its project in
  `harness.yaml`, and the harness runs them as its five commands, with no pack written for the language.
- **A command the project does not declare is never invented.** The lack is reported with what replaces it, and the run
  goes on (REQ-T02-06, criterion 2). Nothing is installed when `install` is missing, files are left as they are when
  `format` is missing, and a missing check is skipped.
- **Adoption proposes, the person decides.** `adopt` lists the commands it finds in an existing project, each with its
  file and line. Nothing is written by the proposal itself: the person confirms what is kept.
- **Nothing changes for the packs that exist.** The generic pack declares no command when a project has no `generic`
  entry, and the Python and TypeScript packs are not touched by it (REQ-T02-06, criteria 7 and 8).

## ⚙️ How it works

```mermaid
flowchart LR
    entry[Engine] --> pack[GenericPack]
    pack -->|configured| declared[(languages entry generic)]
    pack -->|commands, checks, ci_steps| build[_commands_of]
    build --> declared
    pack -->|lacks| replacements[REPLACEMENTS]
    pack -->|propose_commands| proposer[CommandProposer]
    proposer --> scripts[ScriptProposalSource]
    proposer --> steps[StepProposalSource]
    proposer --> markers[MarkerProposalSource]
    pack -->|recognise| markers
    pack -->|entry| entry_out[LanguageConfig of the confirmed proposals]
```

The pack works in four steps:

1. **Configure.** `configured()` of [`generic.py`](generic.py) takes the `generic` entry of the `languages` section of
   `harness.yaml`, or none. A pack without an entry declares no command.
2. **Build the commands.** `commands()`, `checks()` and `ci_steps()` keep the declared commands among the names they
   need, in the order install, format, lint, typecheck, test. Each command is run by the engine as one command line,
   with its working folder. The cost is heavy for `install`, `typecheck` and `test`, light for the others. The declared
   commands are a `LanguageCommandSet` with one field per command name, and each name is looked up in it, so an
   undeclared name is left out.
3. **Report what is not declared.** `lacks()` lists each name the entry does not declare, with its replacement, such as
   "nothing is installed" or "the check is skipped". The engine logs each lack as a warning when it sets the packs up,
   and `hscaffold doctor` reports one warning per lack. The run goes on.
4. **Propose for adopt.** `propose_commands()` hands the folder to [`CommandProposer`](proposal/proposal.py), which
   reads the three sources of [Proposals for adopt](#-proposals-for-adopt). It writes nothing.

A declared entry looks like this:

```yaml
languages:
  - id: generic
    commands:
      install:
        command: go mod download
      lint:
        command: go vet ./...
        working-folder: services/api
      test:
        command: go test ./...
```

Each command is one command line, run without a shell. Its line is refused when it holds a line break, an unclosed
quote, or a shell operator (`&&`, `||`, `|`, `;`, `&`, `>`, `>>` or `<`) as an argument, so a pipe or a chain is never
run. The working folder is a relative POSIX folder that holds no `..` part, no backslash, no leading `/` or `~` and no
drive letter. Without a `working-folder`, the command runs in the project folder (`.`).

The generic pack generates no skeleton, returns no convention test and no rule, and attaches no hook to an edited file.
A declared command works on the whole project, so `hook_commands()` is empty.

Its work does not include:

- a project skeleton: `skeleton()` returns no file, because the pack knows no language;
- a convention test or a rule: `rules()` returns none;
- a hook on each edited file: `hook_commands()` returns none, and the declared commands run on the whole project.

**Optional operations.** Beyond the interface, the pack sets two optional operations of
[`pack.py`](../pack.py), with these defaults on the base class:

- `TAKES_COMMANDS` is `True` here, so the entry may hold `commands`. A pack whose `TAKES_COMMANDS` is `False` refuses
  such an entry in `configured()` with `SELanguagePackCommandsRefusedError`, whose exit code is usage.
- `configured(config)` returns a new pack built on the `generic` entry of `languages`, or on none when the entry is
  absent.
- `lacks()` and `propose_commands(folder)` are the two operations described above, for the declared entry and for
  `adopt`.

## 🔍 Proposals for adopt

`CommandProposer` reads three kinds of source, in this order. The first proposal found for a name wins, so a script
beats a CI step, and a CI step beats a marker file. Proposals are returned in the order install, format, lint,
typecheck, test:

| Order | Source | Where it looks | Cited as |
| --- | --- | --- | --- |
| 1 | [`ScriptProposalSource`](proposal/script/script.py) | The `scripts` of `package.json`, then those of `composer.json`, with the runner picked from `pnpm-lock.yaml` or `yarn.lock` | The line of the script's key |
| 2 | [`StepProposalSource`](proposal/step/step.py) | The steps of the workflows in `.github/workflows/`, sorted by name, then `.gitlab-ci.yml` and `bitbucket-pipelines.yml` | The line of the step's command |
| 3 | [`MarkerProposalSource`](proposal/marker/marker.py) | The marker files at the top of the folder: `go.mod`, `Cargo.toml`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`, `mix.exs` and a `*.sln` | Line 1 of the marker file |

The sources only read. A missing file gives nothing. A file that cannot be read or parsed, or a link that leaves the
project folder, is logged as a warning with its path and gives nothing. No command text is logged, since a command may
hold a secret. A command the declared-command rules refuse is left out.

## 📦 Release

A release of the generic pack builds and publishes the packages that the `generic` entry declares, and nothing else. The
release is declared under a `release` key of the `generic` entry of `languages`, next to its commands
([REQ-T02-07](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-07-a-language-pack-builds-a-release-s-artefacts.md)):

- `version`, the command that writes a release's version. Its arguments hold the `{version}` placeholder, which the
  release replaces with the version;
- `build`, the command that builds the package;
- `files`, the patterns of the files the build makes;
- `publish`, the command that publishes those files.

```yaml
languages:
  - id: generic
    release:
      version:
        command: ./scripts/set-version {version}
      build:
        command: make package
        working-folder: packaging
      files:
        - dist/*.zip
      publish:
        command: ./scripts/upload packaging/dist
```

The `files` patterns are relative to the build's `working-folder`, so `dist/*.zip` here matches `packaging/dist/*.zip`.

Without a `build` command and a `release` section in `harness.yaml`, no package is built: `release_artefacts()` returns
none, and the release goes on with its version step alone, if any. The artefacts come from the `release.artefacts`
entries that name the `generic` pack, in the order declared. `release_version()` lists the `version` command as one step
in its `working-folder`, and returns none when the entry declares no `version`.

## 🕸️ Code graph

![Code graph of the generic pack](.graphify/graph.svg)

The graph links each class to what it uses. The most connected nodes are `GenericPack`, `StepProposalSource`,
`ProposalSource`, `ScriptProposalSource`, `MarkerProposalSource` and `CommandProposer`. The graph is redrawn with
`python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/extension/pack/generic`.

## 📁 Structure

```text
generic/
├── __init__.py                 # the package
├── generic.py                  # GenericPack, the pack of the declared commands
└── proposal/                   # the proposals for adopt
    ├── __init__.py
    ├── proposal.py             # CommandProposer, which keeps the first proposal per name
    ├── source.py               # ProposalSource, the base of the three readers
    ├── marker/
    │   ├── __init__.py
    │   └── marker.py           # MarkerProposalSource, the marker files of the top folder
    ├── script/
    │   ├── __init__.py
    │   └── script.py           # ScriptProposalSource, the scripts of package.json and composer.json
    └── step/
        ├── __init__.py
        └── step.py             # StepProposalSource, the steps of the CI files
```

## 🚀 Usage

Declare the commands of the project in its `harness.yaml`, under the `generic` entry of `languages`, as shown in
[How it works](#️-how-it-works). Then run the harness as usual. Each name left out is logged as a warning when the packs
are set up, and `hscaffold doctor` reports it.

## 📖 Related documentation

- [Language packs](../../../../../docs/specs/03-technical/t02-language-packs/README.md), the technical capability.
- [REQ-T02-06, a generic language pack](../../../../../docs/specs/03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md).
- [I-T02-01, the language pack interface](../../../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [UC-F2-01, scan an existing project](../../../../../docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
- [D45, rules in any language and rule packs](../../../../../docs/specs/06-decisions/product/d45-rules-in-any-language-and-rule-packs.md).
- [The pack folder](../README.md), and its [Python](../python/README.md) and [TypeScript](../typescript/README.md) packs.
