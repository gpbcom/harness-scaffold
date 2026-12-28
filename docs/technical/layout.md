# Repository layout

The repository is one installable package, `hscaffold`, with its code in `src/hscaffold/`, its tests in `tests/` and its
documentation in `docs/`. The layout is specified in [Repository layout](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/repository-layout.md),
and the code of the layers is described in [Architecture](architecture.md).

## Tree

```text
harness-scaffold/
├── pyproject.toml, uv.lock          # the uv project, the console script and the entry points of the packs and adapters
├── src/hscaffold/                   # in layers, each using only the ones below it (D54)
│   ├── command/                     # one Typer command class per command
│   ├── module/                      # the features: setup, adoption, lifecycle, spec, ticket, board, rule, qa
│   ├── engine/                      # what runs and writes
│   │   ├── managed/                 # templates, rendering, manifest, overrides, drift
│   │   └── orchestrator/            # runs (run/), worktrees and hand-offs (worktree/), limits (limit/)
│   ├── extension/                   # what can be plugged in
│   │   ├── registry/                # discovery of packs and adapters through entry points
│   │   ├── catalog/                 # the providers, their models and their tiers
│   │   ├── pack/                    # the language packs: python, typescript, generic
│   │   └── adapter/                 # git/, pm/ and ai/: one folder per service
│   ├── core/                        # the foundations
│   │   ├── config/                  # reading, validating and writing harness.yaml
│   │   ├── credential/              # keyring and environment variables
│   │   ├── exception/               # the roots of the errors and their exit codes
│   │   ├── file/                    # text files, atomic writes and locks
│   │   ├── git/                     # the Git calls
│   │   ├── runnable/                # Runnable, AsyncRunnable and the generic RunnableFactory
│   │   └── terminal/                # the terminal kit: theme, prompts, progress and plain output
│   ├── model/                       # the Pydantic models, in the folders of the code that uses them
│   │                                #   (model/module, model/engine, model/extension, model/core)
│   └── conf/                        # the engine's data, and no code
│                                    #   app.yaml (one section per catalogue), logger.yaml, templates/<owner>/
├── tests/                           # the same folders as src/hscaffold/, plus convention/, contract/ and layout/
│                                    #   contract/ (every pack and adapter), e2e/ (init and adopt on temporary folders)
├── packaging/                       # the cx_Freeze set-up, the Homebrew, winget and Scoop manifests, install scripts
├── docs/                            # manual/, technical/, specs/ and tickets/<ID>/; mkdocs.yml at the root
├── assets/                          # the logo, a placeholder until the owner provides it
└── .github/workflows/               # CI on Windows, macOS and Linux, and the release pipeline
```

## What each folder holds

- **`src/hscaffold/`** is the engine. It holds the six layers, `command`, `module`, `engine`, `extension`, `core` and
  `model`, and nothing beside them. The layer a folder belongs to is its first word below `src/hscaffold/`.
- **`src/hscaffold/conf/`** is the engine's data and no code (D56, [decision](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
  `app.yaml` holds every catalogue in its own section, `logger.yaml` the logging, and `templates/<owner>/` the templates
  of the pack or adapter that renders them. Apart from `README.md`, no other Markdown file and no other YAML file is
  kept in `src/hscaffold/`.
- **`tests/`** mirrors `src/hscaffold/` folder by folder. Its sub-folders hold the tests of a kind:
  - **`tests/contract/`** holds the contract tests of every pack and adapter, one folder per kind of service;
  - **`tests/convention/`** holds the rules of the code, such as the layers, the file shape and the docstrings;
  - **`tests/layout/`** holds the tests of the repository itself, such as the documentation pages checked here.
- **`docs/`** holds the manual (`manual/`), the technical documentation (`technical/`), the specifications (`specs/`) and
  the tickets of the roadmap (`tickets/<ID>/`). The site is built from `mkdocs.yml` at the root.
- **`packaging/`** holds what turns the package into an installable program for Windows, macOS and Linux.
- **`.github/workflows/`** holds the CI, which runs the tests on the three systems, and the release pipeline.

## Rules of the layout

- Every package folder of `src/hscaffold/` and of `tests/` has one singular word as its name. A multi-word name is
  nested, so `git/host/` is used and never `git_hosts/`.
- A file never repeats the start of the folder it sits in: `spec/init.py`, never `spec_init.py`.
- Each layer uses only the layers below it, and the `layer-imports` rule of `tests/convention/` checks it.
- A pack or an adapter imports the engine's interfaces, never another pack or adapter.

<p align="center"><sub>Part of <a href="https://github.com/gpbcom/harness-scaffold/blob/develop/docs/technical/README.md">Technical documentation</a> · <a href="https://github.com/gpbcom/harness-scaffold/blob/develop/docs/README.md">Harness-Scaffold</a></sub></p>
