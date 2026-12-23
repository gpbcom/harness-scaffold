# 🎫 T0.10: First frozen binary built by cx_Freeze on the three operating systems

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.10](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S03](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03), no fixed dates (sprints are ordering groups): The terminal kit, a first binary and the documentation base
- **Epic:** [E0.3 Terminal and packaging](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the terminal kit and the first frozen binary

## 🔭 What it delivers

- The cx_Freeze set-up that freezes `hscaffold` into a binary that needs no Python, in `packaging/`, as [REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) states and [D17](../../specs/06-decisions/distribution/d17-install-channels.md) chooses.
- A CI job in `.github/workflows/` that freezes `hscaffold` on each of the Windows, macOS and Linux runners, runs the built binary with no Python on its path and uploads the build artefact, as [REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md) states under its tests.
- A freeze that holds the registry of T0.07, with a test that `--version` and a registry listing work in the binary, as the [P0 risks](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#risks) table says (Proposed).

## 📚 Features, use cases and business rules

- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T01-05: Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `packaging/` as the place of the cx_Freeze set-up.
- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the technical capability whose first frozen binary P0 builds.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a packaging set-up and a CI job, and no front end.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): NFR-PLAT-02, the frozen binary needs no Python on the three systems.
- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-01, `hscaffold --version` prints in under 1 second from a cold start (Proposed target).

## ☑️ Acceptance criteria

1. **Given** a runner of each of Windows, macOS and Linux, **when** the job freezes `hscaffold` and runs the built binary with no Python on its path, **then** it prints `--version` and exits 0. ([REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
2. **Given** the job has built the binary, **when** it ends, **then** the build artefact is uploaded by the job. ([REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
3. **Given** the binary run twice, **when** `--version` is asked, **then** the outputs are the same. ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))
4. **Given** the frozen binary, **when** the registry lists the packs and adapters, **then** it works as the registry of the Python package does (Proposed). ([REQ-T01-05](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [REQ-T10-01](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md))

## 🚫 Out of scope

- Signing of the binaries, see [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md).
- Every platform, every install channel and the release pipeline, see [P9](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md).
- The README skeleton and the MkDocs Material site, see [T0.11](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements that state them.
- Criteria 1 and 2 are the "done when" of the roadmap row; criterion 3 comes from REQ-T10-01 (criterion 6); criterion 4 comes from the P0 risk mitigation, marked Proposed there.
- The `init --config` run, third-party packs, archive names and contents, and the 2 second target of REQ-T10-01 are left to P9, since the roadmap row does not give them to T0.10.
- The under 1 second start-up of NFR-PERF-01 is a Proposed target, a budget to keep and not a measured gate of this ticket's "done when".
