# 🎫 T9.12: Release 1.0

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.12](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S25](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25), no fixed dates (sprints are ordering groups): Documentation published and 1.0 released
- **Epic:** [E9.3 Release](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the 1.0 release through the harness's own release flow

## 🔭 What it delivers

- The 1.0 changelog in `CHANGELOG.md` and the release notes and test reports in `docs/releases/`, written by the release flow of F6, as [UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md) states.
- The tag `1.0.0` and its GitHub release, holding the binaries and `SHA256SUMS`, as [REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md) states.
- Every channel of [D17](../../specs/06-decisions/distribution/d17-install-channels.md) publishing 1.0, installed on clean machines of Windows, macOS and Linux with the commands of the [demo](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#demo).
- The documentation site showing 1.0, as [REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) states.
- The scored head-to-head of T9.15, passed first and published with the release, as [REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md) and [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md) state.

## 📚 Features, use cases and business rules

- [📝 UC-F6-06: Release a version](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md): "A person starts a release on the development branch" and the host writes, merges, tags and publishes it.
- [📏 BR-F6-03: A release reaches the main branch by itself](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md): "No release reaches the main branch without its test reports."
- [📏 BR-F6-01: Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): only `release/` and `hotfix/` branches go to the main branch.
- [🗃️ E-F6-03: Release](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md): the version is `x.y.z`, the tag `v<version>`, the notes `docs/releases/v<version>/RELEASE_NOTES.md`.
- [🔀 FL-F6-02: Release a version](../../specs/02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md): "A failing suite stops it before any tag."
- [📌 REQ-T10-07: One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md): the install smoke tests "on clean machines of the three systems (T9.12, release 1.0)".
- [📌 REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): it "publishes the result with 1.0: it is the exit test of 1.0".
- [📌 REQ-T11-02: Documentation site published at each release](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md): the site the release publishes.
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): starting a release is the person's decision.
- [📜 D17: Install channels](../../specs/06-decisions/distribution/d17-install-channels.md): binaries on every GitHub release, PyPI, a Homebrew tap, winget and Scoop, and install scripts.
- [📜 D46: Scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): the head-to-head is a prerequisite of the 1.0 release.

## 🏗️ Technical pages it builds on

- [🏗️ REQ-T10-07: One release pipeline for every channel](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md): one workflow started by one tag, and a failure at any step publishes nothing.
- [🏗️ REQ-T11-06: The head-to-head against BMAD and OpenSpec](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md): the result is published with the release, and no page claims what it does not show.
- [🏗️ GitHub adapter](../../technical/adapters/github.md): the release job opens the pull request from `release/<version>`, tags the main branch and publishes the release.

## 🖥️ Screens touched

- ➖ No screen: the ticket touches no front end, and releasing a version has no terminal screen.

## 📊 Budgets touched

- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the install of every channel of D17 is tested on its own system.
- [⏱️ Security](../../specs/05-non-functional/security.md#measure): 0 artefacts of a release without a checksum, and 0 known high or critical vulnerabilities in the locked dependencies at release (Proposed).

## ☑️ Acceptance criteria

1. **Given** the head-to-head of T9.15, **when** the person starts the 1.0 release, **then** it has passed first: on every criterion that can be built the engine scores at least as high as BMAD and OpenSpec, or the gap is listed. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))
2. **Given** every suite passes on the release commit, on Windows, macOS and Linux, **when** the release flow runs, **then** `CHANGELOG.md` has the 1.0 section and `docs/releases/` holds the release notes and the test reports. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md))
3. **Given** the release has run, **when** its tag and GitHub release are read, **then** the `1.0.0` tag exists and its release holds the binaries and `SHA256SUMS`. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [📌 REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md))
4. **Given** clean machines of Windows, macOS and Linux, **when** `hscaffold` is installed by each of the five channels, where the channel exists for that system, **then** `hscaffold --version` prints `1.0.0`, and `hscaffold init` sets up a sample project on which `hscaffold doctor` passes. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md))
5. **Given** the release is published, **when** the documentation site is opened, **then** it shows 1.0. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md))
6. **Given** the release is published, **when** its pages are read, **then** the scored head-to-head of T9.15 is published with it, and no page claims to beat a contender on a criterion the result does not show. ([📏 BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md), [📝 UC-F6-06](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md))

## 🚫 Out of scope

- The binaries, packages, manifests, install scripts, checksums and the release pipeline, built by [T9.01 to T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The user manual, the documentation site and the README, see [T9.08, T9.10 and T9.11](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).
- The head-to-head scripts and their scoring, see [T9.15](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The source project's migration to the published 1.0, see [P10](../../specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md).

## 🧐 Assumptions

- The person starts the release, creates what it needs outside the repository (package index, tap, winget and Scoop repositories, tokens, GitHub Pages) and no agent tags, merges or publishes. Whether those settings exist is not verified, so criteria 3 to 6 can be checked only after the person's release.
- How the F6 release flow combines with this repository's `.github/workflows/release.yml`, which starts on a `v*` tag, is not settled for Harness-Scaffold's own 1.0. The most conservative option is to use the existing `release/` branch, automerge and tag pipeline, with no new publishing path.
- The roadmap writes the tag as `1.0.0`; E-F6-03 and `release.yml` use `v<version>`, so the tag is taken to be `v1.0.0`, with its files under `docs/releases/v1.0.0/`.
- `pyproject.toml` holds version `0.1.0.dev0`, and the pipeline refuses a tag that differs from it, so the ticket sets `1.0.0`, though the roadmap row names only `CHANGELOG.md` and `docs/releases/`.
- `docs/head-to-head/result.md` is still a stand-in result with the full run pending. The maintainer runs it with the real tools before 1.0, and no score is written by an agent.
- "Published with the release" may need `docs/head-to-head/` to enter the built site, which `mkdocs.yml` leaves out today; publishing it is taken to be part of this ticket.
- [Q4](../../specs/07-questions/q4-code-signing-of-the-binaries.md) (signing) is open: the release notes say which artefacts are unsigned.
- [Q1](../../specs/07-questions/q1-minimum-python-version.md) (Python versions of the PyPI package) is open: the versions the package declares today are kept.
- The specifications used here are marked proposed, waiting for the owner's confirmation of their "(Proposed)" items.
