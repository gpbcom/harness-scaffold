# 🎫 T9.09: Technical documentation and guides to write a pack or an adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.09](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed dates: scripts, trust and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head
- **Epic:** [E9.2 Documentation](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the user manual, the technical documentation and guides, the site published at each release, and the README with the logo

## 🔭 What it delivers

- The technical documentation in Markdown in `docs/technical/`: the architecture (with a Mermaid diagram), the engine, and the interfaces of packs and adapters, each with its operations, models, errors and contract tests, as [📌 REQ-T11-04 Technical documentation](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md).
- The guide to write a language pack, from an empty package to a registered pack that passes its contract tests, as [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).
- The guide to write an adapter (Git host, project management tool or AI coding tool), as [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).
- A test that runs the guides' code: a sample pack and a sample adapter, written by following the guides, register through the entry points and pass `tests/contract/`, as [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T11-04 Technical documentation](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)
- [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T08-01 Credentials in the operating system's keyring](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)

## 🏗️ Technical pages it builds on

- [🛠️ Technical documentation](../../technical/README.md): the folder `docs/technical/` that the ticket fills, where four adapter pages are written so far and the architecture and the guides are still to come.
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md): the capability that specifies the technical documentation and the guides.

## 🖥️ Screens touched

- ➖ No screen: the ticket writes Markdown pages and a test, and changes no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the pack and the adapter built from the guides must pass the contract tests on the three systems (REQ-T11-05).

## ☑️ Acceptance criteria

1. **Given** `docs/technical/`, **when** it is read, **then** it holds the architecture with a Mermaid diagram, the layout of the repository, the configuration `harness.yaml` and the coding rules the code follows. ([📌 REQ-T11-04](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), [📌 REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md))
2. **Given** each interface I-T02-01, I-T03-01, I-T04-01 and I-T05-01, **when** the documentation is read, **then** each has a page with its operations, its models, its errors and its contract tests, and the page agrees with the code's signatures. ([📌 REQ-T11-04](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md))
3. **Given** the documentation, **when** it names a file or a class, **then** it exists, and every relative link of the pages resolves. ([📌 REQ-T11-04](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md))
4. **Given** the documentation, **when** it describes how a pack or an adapter registers, **then** it names the entry-point group and shows a working example. ([📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [📌 REQ-T11-04](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md))
5. **Given** the pack guide, **when** it is followed from an empty package, **then** it covers the layout, the `pyproject.toml` entry point, the interface, what a pack holds, the templates, the toolchain defaults and the contract tests. ([📌 REQ-T11-05](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
6. **Given** the adapter guide, **when** it is followed for a kind chosen, **then** it covers that kind's interface, the scopes and degradations, the credentials through the keyring and the contract tests. ([📌 REQ-T11-05](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), [📌 REQ-T08-01](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md))
7. **Given** a clean environment, **when** a test follows each guide step by step, **then** the sample pack and the sample adapter are found by the registry and pass `tests/contract/`. ([📌 REQ-T11-05](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), [📌 REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md))
8. **Given** an interface whose signature changes, **when** the tests run, **then** one fails until the page and the guide are updated. ([📌 REQ-T11-04](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), [📌 REQ-T11-05](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md))

## 🚫 Out of scope

- The user manual, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The documentation site and its link check at each release, see [T9.10](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The README with the owner's logo, see [T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The pages of the agent run contract, the template layout and the capture interface (I-T06-01, I-T07-01, I-T12-01), which the roadmap row does not name for this ticket.
- Guides for later languages such as Go and Rust, which [REQ-T11-05](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md) leaves out of the first version.

## 🧐 Assumptions

- The roadmap row names the interfaces I-T02-01, I-T03-01, I-T04-01 and I-T05-01 only, so the pages of I-T06-01, I-T07-01 and I-T12-01 that REQ-T11-04 also lists are left out of this ticket.
- The test that compares the signatures of the pages with the abstract classes is Proposed in REQ-T11-04 (criterion 3), and is built as proposed.
- How to publish a pack and how to propose it for the first-party set is Proposed in REQ-T11-05 (criterion 5), and is written as proposed.
- The review by a person who has not written a pack is Proposed in REQ-T11-05, and is not a condition of this ticket.
- The documentation is written for the interfaces as the code of P2 to P5 has them, which the ticket's prerequisites have merged.
