# 🛠️ Technical documentation

The technical documentation of Harness-Scaffold: how the engine is built, how its interfaces are shaped, how to write a language pack or an adapter, and how each adapter reaches its service with the least privilege it needs. Its specification is [T11 Documentation](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t11-documentation/README.md), and it is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).

## Architecture

- [Architecture](architecture.md): the layers of the engine, `command`, `module`, `engine`, `extension`, `core` and `model`, and how a project plugs into them.
- [Repository layout](layout.md): the one package `hscaffold`, its code in `src/hscaffold/`, its tests in `tests/` and its documentation in `docs/`.
- [Configuration](configuration.md): the `harness.yaml` file, its top-level keys, their defaults and the model that validates each one.
- [Coding rules](coding-rules.md): the rules the engine's code follows, taken from `AGENT.md` and its own section.
- [Parity checklist](parity.md): every item of the bootstrap harness, the engine feature that replaces it and the test that proves it, with the rows that still fail.

## Interfaces

- [Language pack interface](interfaces/language-pack.md): the contract a language pack implements, the commands of its toolchain, its skeleton and its rules.
- [Git host interface](interfaces/git-host.md): the contract a Git host adapter implements, such as pushing a branch or opening a pull request.
- [Project-management tool interface](interfaces/pm-tool.md): the contract a project-management adapter implements, for the board, the claims and the filed issues.
- [AI coding tool interface](interfaces/ai-tool.md): the contract an AI coding tool adapter implements, for the harness files of one tool and its headless agents.
- [Capture interface](interfaces/capture.md): the contract a capture driver implements, which photographs the screens of a project, its versions and its registration.

## Guides

- [Write a language pack](guides/pack.md): from an empty Python package to a language pack that passes the contract tests.
- [Write an adapter](guides/adapter.md): from an empty Python package to an adapter that the engine finds through its registry.

## Adapters

- [GitHub adapter](adapters/github.md): the Git host adapter for GitHub, its configuration, its least-privilege token scopes and its automerge.
- [GitHub Projects adapter](adapters/github-projects.md): the project-management adapter for GitHub Projects, and the least-privilege token scopes of each feature.
- [GitLab adapter](adapters/gitlab.md): the Git host adapter for GitLab, on gitlab.com or a self-managed instance, its configuration, its least-privilege token scopes and its degradations.
- [GitLab issues and boards adapter](adapters/gitlab-issues.md): the project-management adapter for GitLab issues and boards, its columns, and the least-privilege token scopes of each feature.
