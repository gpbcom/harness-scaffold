<h1 align="center">🛠️ Technical documentation</h1>

<p align="center">
  <strong>How the engine is built, and how to write a pack or an adapter.</strong>
</p>

The technical documentation of **Harness-Scaffold**: how the engine works, and how each Git host, AI coding tool and
project-management adapter is built. It is specified in [T11 Documentation](../specs/03-technical/t11-documentation/README.md)
and filled from P9 of the [roadmap](../specs/00-vision/roadmap/README.md) on. The pages written so far describe the
adapters that exist already.

> [!NOTE]
> **Status:** the GitHub and GitLab adapters are documented. The other adapters, the engine's architecture and the guides
> for pack and adapter authors come with their phases of the roadmap.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Pages](#-pages)

## 🔭 Overview

This folder holds the technical chapters of the engine. Each chapter is a page of its own, linked from the list of
[Pages](#-pages) below and from [index.md](index.md). The functional side, what users can do, is specified in
[docs/specs/02-functional](../specs/02-functional/).

The chapters follow the specifications they implement: [T3 Git host adapters](../specs/03-technical/t03-git-host-adapters/README.md)
for the Git host adapters, and [T8 Credentials and safety](../specs/03-technical/t08-credentials-and-safety/README.md)
for the token scopes and the actions reserved to a person.

## 💼 Business logic

The pages state the rules a company relies on, each with its ID:

- A Git host adapter reads and writes the repository on the host the company chose, with a token of its own
  ([REQ-T03-02](../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)).
- Each adapter documents the least-privilege token scopes it needs, so that a person grants no more than the engine uses
  ([REQ-T08-05](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)).
- An agent never takes the actions reserved to a person, such as a merge or a release
  ([REQ-T08-04](../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## ⚙️ How it works

The adapters of this folder are the Git host adapters of the engine. Each implements the same interface,
[I-T03-01](../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), and the
engine calls it without knowing the host.

```mermaid
flowchart LR
    Engine[Engine] --> Interface[Git host interface I-T03-01]
    Interface --> GitHub[GitHub adapter]
    Interface -.-> Others[Other host adapters, to come]
    GitHub --> Token[github credential]
    GitHub --> Api[GitHub REST and GraphQL]
```

The GitHub adapter is described in [adapters/github.md](adapters/github.md): its configuration, its capabilities, its
credential, its scopes, its automerge, the `needs-person` path, its errors and the recorded API its tests replay.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code.

## 📁 Structure

```text
docs/technical/
├── README.md          # this page
├── index.md           # the entry point of the technical documentation
└── adapters/
    ├── github.md      # the GitHub adapter and its least-privilege token scopes
    └── gitlab.md      # the GitLab adapter, its token scopes and its degradations
```

## 📄 Pages

- [index.md](index.md): the entry point of the technical documentation.
- [adapters/github.md](adapters/github.md): the GitHub adapter and its least-privilege token scopes.
- [adapters/gitlab.md](adapters/gitlab.md): the GitLab adapter, its least-privilege token scopes and its degradations.
