🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P9: Distribution, documentation and 1.0

# 🛣️ P9: Distribution, documentation and 1.0

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P9 builds every install channel of [D17](../../../06-decisions/distribution/d17-install-channels.md) from one release pipeline, with checksums and signing, then the README, the user manual, the technical documentation with its guides, the documentation site, and the 1.0 release.
> It builds no new engine feature: what P0 to P8 built is packaged, installed on clean machines and documented. SimpleERP's own migration is left to [P10](11-p10-simpleerp-on-harness-scaffold.md).

## <a id="goal"></a>🎯 Goal

At the end of P9, a [platform engineer](../../../01-users/personas/u04-platform-engineer.md) installs `hscaffold` 1.0 on Windows, macOS or Linux by any channel and runs it with no further step, and a [developer](../../../01-users/personas/u02-developer.md) or an [adapter contributor](../../../01-users/personas/u07-adapter-contributor.md) finds the answer to what they need in the documentation:

- **Every channel of [D17](../../../06-decisions/distribution/d17-install-channels.md)** ([T10](../../../03-technical/t10-distribution/README.md)): cx_Freeze binaries on every GitHub release, the PyPI package for `uv tool` and `pipx`, a Homebrew tap, winget and Scoop, and install scripts for shells and PowerShell.
- **One release pipeline** produces every channel from one tag ([REQ-T10-07](../../../03-technical/t10-distribution/README.md)), with checksums, and signatures as far as [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) allows.
- **A README in the shape of SimpleERP's** with the owner's logo ([T11](../../../03-technical/t11-documentation/README.md), [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)).
- **A user manual, technical documentation and the guides to write a language pack or an adapter** ([REQ-T11-03 to REQ-T11-05](../../../03-technical/t11-documentation/README.md)), as Markdown in `docs/`.
- **A MkDocs Material site** published on GitHub Pages at each release ([D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)).
- **A plugin in the marketplaces** of the AI coding tools, which installs the engine and its skills ([REQ-T10-08](../../../03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)).
- **Telemetry, opt-in and off by default**, counting only commands and outcomes ([REQ-T01-08](../../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](../../../06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)).
- **The head-to-head** against BMAD and OpenSpec, scripted on two sample projects and published with 1.0, the exit test of the release ([REQ-T11-06](../../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- **Release 1.0**, made with the harness's own release flow of [F6](../../../02-functional/f06-board-gitflow-and-release/README.md).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [T10 Distribution](../../../03-technical/t10-distribution/README.md) and [T11 Documentation](../../../03-technical/t11-documentation/README.md), which serve every functional capability from [F1](../../../02-functional/f01-project-setup/README.md) to [F8](../../../02-functional/f08-qa-persona-fleet/README.md).

| Item | What P9 builds | Closed in |
| --- | --- | --- |
| REQ-T10-01 ([T10](../../../03-technical/t10-distribution/README.md)) | Frozen binaries for Windows, macOS and Linux, from the first one of T0.10 | P9 |
| REQ-T10-02 ([T10](../../../03-technical/t10-distribution/README.md)) | The PyPI package, installable by `uv tool` and `pipx`. The supported Python versions wait for [Q1](../../../07-questions/q1-minimum-python-version.md) | P9 |
| REQ-T10-03 ([T10](../../../03-technical/t10-distribution/README.md)) | The Homebrew tap | P9 |
| REQ-T10-04 ([T10](../../../03-technical/t10-distribution/README.md)) | The winget manifest and the Scoop bucket | P9 |
| REQ-T10-05 ([T10](../../../03-technical/t10-distribution/README.md)) | `install.sh` and `install.ps1`, which download the right binary | P9 |
| REQ-T10-06 ([T10](../../../03-technical/t10-distribution/README.md)) | Checksums of every artefact, and signatures subject to [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) | P9 |
| REQ-T10-07 ([T10](../../../03-technical/t10-distribution/README.md)) | One release pipeline for every channel, from one tag | P9 |
| REQ-T10-08 ([T10](../../../03-technical/t10-distribution/README.md)) | A plugin in the marketplaces of Claude Code and Codex, which installs the engine and its skills. Nothing changes for a person who does not use it | P9 (T9.13) |
| REQ-T01-08 ([T1](../../../03-technical/t01-engine-core/README.md)) | Telemetry, opt-in and off by default ([D50](../../../06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)). With no key set, nothing is sent and today's behaviour is unchanged | P9 (T9.14) |
| REQ-T11-06 ([T11](../../../03-technical/t11-documentation/README.md)) | The scripted head-to-head against BMAD and OpenSpec, its result published with 1.0 ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)) | P9 (T9.15) |
| REQ-T11-01 ([T11](../../../03-technical/t11-documentation/README.md)) | The README in the shape of SimpleERP's, with the owner's logo | P0 (skeleton, T0.11), P9 |
| REQ-T11-02 ([T11](../../../03-technical/t11-documentation/README.md)) | The documentation site published at each release | P0 (skeleton, T0.11), P9 |
| REQ-T11-03 ([T11](../../../03-technical/t11-documentation/README.md)) | The user manual | P9 |
| REQ-T11-04 ([T11](../../../03-technical/t11-documentation/README.md)) | The technical documentation | P9 |
| REQ-T11-05 ([T11](../../../03-technical/t11-documentation/README.md)) | The guides to write a language pack or an adapter | P9 |
| REQ-T09-03, REQ-T09-04 ([T9](../../../03-technical/t09-terminal-experience/README.md)) | Plain output and every terminal of the three systems, exercised on the installed binary | P0, checked in P9 |
| REQ-T08-03 ([T8](../../../03-technical/t08-credentials-and-safety/README.md)) | No credential in a release artefact, a log or the published site | P4, checked in P9 |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E9.1 | Distribution | The seven channels and checks of [T10](../../../03-technical/t10-distribution/README.md), from the binaries to the one pipeline | `packaging/{freeze,pypi,homebrew,winget,scoop,install,checksums,marketplaces}/`, `.github/workflows/{package-binaries,package-pypi,package-checksums,release}.yml`, `src/hscaffold/telemetry/`, `tests/e2e/packaging/`, `tests/telemetry/` | 9: T9.01 to T9.07, T9.13, T9.14 | One channel per agent: binaries, PyPI, Homebrew, winget and Scoop, install scripts; the checksum and signing step; the pipeline that calls them; the marketplace plugin; the opt-in telemetry |
| E9.2 | Documentation | The user manual, the technical documentation and guides, the site published at each release, and the README with the logo | `docs/manual/`, `docs/technical/`, `docs/index.md`, `mkdocs.yml`, `README.md`, `assets/`, `.github/workflows/docs-site.yml` | 4: T9.08 to T9.11 | One manual chapter per capability; the pack and adapter guides; the site build and its link check; the README check |
| E9.3 | Release | The 1.0 release through the harness's own release flow | `CHANGELOG.md`, `docs/releases/`, `tests/e2e/benchmark/`, `docs/head-to-head/` | 2: T9.12, T9.15 | The changelog and notes; the install smoke tests on clean machines; the scripted head-to-head and its published result |

**Total: 3 epics, 15 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates. A ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprint numbers continue across the whole roadmap: P9 holds S23, S24 and S25.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S23](#s23) | T9.01 Binaries for every platform · T9.02 PyPI package · T9.03 Homebrew tap · T9.04 winget and Scoop · T9.14 Telemetry, opt-in and off by default | The four package channels and the opt-in telemetry | `hscaffold --version` after an install by each of the four channels, on clean machines |
| [🗓️ S24](#s24) | T9.05 Install scripts · T9.06 Checksums and signing · T9.07 One release pipeline for every channel · T9.09 Technical documentation and guides to write a pack or an adapter · T9.13 A plugin in the AI coding tools' marketplaces · T9.15 The head-to-head against BMAD and OpenSpec | The scripts, the trust checks and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head | One tag on a test repository produces every channel, with checksums |
| [🗓️ S25](#s25) | T9.08 User manual · T9.10 Documentation site published at each release · T9.11 README with the owner's logo · T9.12 Release 1.0 | Documentation published and 1.0 released | The [demo](#demo) of this page |

**Total: 15 tickets** (S23 5, S24 6, S25 4). In S25, T9.08, T9.10 and T9.11 start together, none waiting for another, each once its own prerequisites are merged, and T9.12 waits for the three, with T6.06, T9.13 and T9.15 (the prerequisites of the ticket graph, [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)).

### <a id="s23"></a>S23: the four package channels

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T9.01 Binaries for every platform | The cx_Freeze build of T0.10 extended to the whole engine, its packs and adapters, for Windows, macOS and Linux, each binary a single download that needs no Python ([REQ-T10-01](../../../03-technical/t10-distribution/README.md), [D17](../../../06-decisions/distribution/d17-install-channels.md)). The entry points of the first-party packs and adapters are included, so the registry finds them in the frozen binary ([REQ-T01-05](../../../03-technical/t01-engine-core/README.md)). | `packaging/freeze/`, `.github/workflows/package-binaries.yml` | On a clean runner of each of the three systems with no Python, `hscaffold --version` and `hscaffold init --config sample.yaml` (a sample `harness.yaml`) run from the downloaded binary, and the sample project is generated. |
| T9.02 PyPI package | The built wheel and source package of `harness-scaffold`, with its metadata, its entry point and its licence ([REQ-T10-02](../../../03-technical/t10-distribution/README.md), [D8](../../../06-decisions/vision/d8-apache-2-licence.md)). Python versions as [Q1](../../../07-questions/q1-minimum-python-version.md) decides. Published to the test index first (Proposed). | `packaging/pypi/`, `pyproject.toml`, `.github/workflows/package-pypi.yml` | `uv tool install` and `pipx install` of the built package, from a clean environment on the three systems, give a working `hscaffold --version`, and `twine check` (or the equivalent) passes on the artefacts. |
| T9.03 Homebrew tap | The Homebrew formula for macOS and Linux, pointing to the release binaries and their checksums ([REQ-T10-03](../../../03-technical/t10-distribution/README.md)). Where the tap repository lives is not decided (Proposed: its own repository of the project's organisation). | `packaging/homebrew/` | `brew install` of the formula from the local tap on macOS and Linux runners installs the binary, `brew test` passes, and `brew audit` reports nothing. |
| T9.04 winget and Scoop | The winget manifest and the Scoop bucket manifest for Windows, pointing to the release binary and its hash ([REQ-T10-04](../../../03-technical/t10-distribution/README.md)). | `packaging/winget/`, `packaging/scoop/` | `winget validate` passes on the manifest, and `scoop install` from the local bucket on a Windows runner installs a working `hscaffold`. |
| T9.14 Telemetry, opt-in and off by default | A `telemetry` key of `harness.yaml`, off unless the person turns it on, that counts only commands and outcomes, never code, a path, a name or a content, and says what it would send before it sends anything ([REQ-T01-08](../../../03-technical/t01-engine-core/requirements/req-t01-08-telemetry-opt-in-and-off-by-default.md), [D50](../../../06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)). It feeds the head-to-head and the upkeep of the adapters. | `src/hscaffold/telemetry/`, `tests/telemetry/` | With no `telemetry` key, no network call is made by any command, shown by a test that fails on one. With it on, a sample run sends only a command name and its outcome, and a planted path, name and file content are in none of the payload. Today's behaviour is unchanged and the existing tests pass as they are. |

### <a id="s24"></a>S24: scripts, trust and the one pipeline

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T9.05 Install scripts | `install.sh` for shells and `install.ps1` for PowerShell, which detect the platform, download the right binary from the release, check its checksum and install it, and say what they did ([REQ-T10-05](../../../03-technical/t10-distribution/README.md), [REQ-T09-06](../../../03-technical/t09-terminal-experience/README.md)). They write no credential, and refuse a download whose checksum differs. | `packaging/install/`, `tests/e2e/packaging/install/` | On the three systems, the script installs a working `hscaffold` from a test release. With a tampered binary, it stops with a message naming the checksum and installs nothing. Running it twice changes nothing ([REQ-T01-03](../../../03-technical/t01-engine-core/README.md)). |
| T9.06 Checksums and signing | A checksum file for every artefact of a release, checked by the install scripts and the package manifests, and the signature of the artefacts as far as [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) decides (Apple notarisation, Windows Authenticode). Until it is decided, only the checksums and the pipeline's signed provenance are in scope (Proposed). | `packaging/checksums/`, `.github/workflows/package-checksums.yml` | The release job writes `SHA256SUMS` for every artefact, and `sha256sum -c` (or `shasum -a 256 -c`, `Get-FileHash` on Windows) passes on each system. A changed artefact fails the check. |
| T9.07 One release pipeline for every channel | One workflow, started by one tag, that builds the binaries on the three systems, the PyPI package, the Homebrew formula, the winget and Scoop manifests and the install scripts, writes the checksums, and attaches or publishes each ([REQ-T10-07](../../../03-technical/t10-distribution/README.md), [D17](../../../06-decisions/distribution/d17-install-channels.md)). The publishing steps run only on a real release tag, and a dry run builds everything and publishes nothing. | `.github/workflows/release.yml` | A dry run on a test tag builds every artefact and publishes none. A step that fails stops the pipeline before anything is published. The job's logs hold no credential ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)). |
| T9.09 Technical documentation and guides to write a pack or an adapter | The technical documentation in Markdown in `docs/technical/`: the architecture, the engine, the interfaces of packs and adapters ([I-T02-01](../../../03-technical/t02-language-packs/README.md), [I-T03-01](../../../03-technical/t03-git-host-adapters/README.md), [I-T04-01](../../../03-technical/t04-project-management-adapters/README.md), [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/README.md)), and the two guides, each walking the [adapter contributor](../../../01-users/personas/u07-adapter-contributor.md) from an empty package to a registered, tested pack or adapter ([REQ-T11-04](../../../03-technical/t11-documentation/README.md), [REQ-T11-05](../../../03-technical/t11-documentation/README.md)). | `docs/technical/` | The guide's code is run by a test: a sample pack and a sample adapter written by following the guide register through the entry points and pass `tests/contract/`. Every link of the pages resolves. |
| T9.13 A plugin in the AI coding tools' marketplaces | The plugin for the marketplaces of Claude Code and Codex, which installs the engine from the PyPI package of [T9.02](#s23) and its skills ([T6.13](07-p6-board-gitflow-and-release.md)) ([REQ-T10-08](../../../03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)). | `packaging/marketplaces/` | The plugin's manifests pass the marketplaces' own validators. Installing the plugin on a clean machine gives a working `hscaffold --version` and the skills of the project. A person who never uses the plugin sees no change, and the existing tests pass as they are. |
| T9.15 The head-to-head against BMAD and OpenSpec | A script that runs the engine, BMAD and OpenSpec on two sample projects and scores every criterion of the benchmark of BMAD and OpenSpec (2026-12-03) that can be built, written to `docs/head-to-head/`, with its method ([REQ-T11-06](../../../03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). It is the exit test of 1.0: community and maturity are tracked, not scored. It installs the engine from the built package, and uses the additions of P3 to P7. | `tests/e2e/benchmark/`, `docs/head-to-head/` | The script runs twice on the two samples and gives the same scores. Every criterion that can be built scores the engine at least as high as each other tool, or the report lists the criterion and its gap. Nothing in the engine changes, and today's behaviour is unchanged. |

### <a id="s25"></a>S25: documentation published and 1.0

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T9.08 User manual | The manual in `docs/manual/`, one chapter per functional capability from [F1](../../../02-functional/f01-project-setup/README.md) to [F8](../../../02-functional/f08-qa-persona-fleet/README.md), each with the commands to type and what they print, and the install page for every channel ([REQ-T11-03](../../../03-technical/t11-documentation/README.md)). | `docs/manual/` | Every command shown in the manual runs in a test on the sample project and its output matches the page. Every command of `hscaffold --help` appears in the manual. |
| T9.10 Documentation site published at each release | The MkDocs Material site built from `docs/` with its navigation and search, and published on GitHub Pages by the release pipeline ([REQ-T11-02](../../../03-technical/t11-documentation/README.md), [D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md)). | `mkdocs.yml`, `docs/index.md`, `.github/workflows/docs-site.yml`, `.github/workflows/release.yml` | `mkdocs build --strict` passes with no broken link. The release workflow publishes the site on a test tag, and the page of the manual opens at its public address. |
| T9.11 README with the owner's logo | The README in the shape of SimpleERP's root one, with the logo the owner provides in place of the placeholder, a Mermaid diagram, the install commands of every channel and a link to the site ([REQ-T11-01](../../../03-technical/t11-documentation/README.md), [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)). | `README.md`, `assets/` | The logo file the owner gave is in `assets/` and shown by the README and the site. The README check prints nothing. If the owner has not given the logo, the ticket is not done and the placeholder stays. |
| T9.12 Release 1.0 | The 1.0 release made by the release flow of [F6](../../../02-functional/f06-board-gitflow-and-release/README.md): the changelog and notes, the tag, every channel, and the site. The install on clean machines of the three systems by each channel, with the demo's commands, is its acceptance. The head-to-head of [T9.15](#s24) has passed first, as the exit test of 1.0 ([D46](../../../06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)). | `CHANGELOG.md`, `docs/releases/` | The `1.0.0` tag exists, its GitHub release holds the binaries and `SHA256SUMS`, the five channels install it on clean machines, and the published site shows 1.0. The scored head-to-head of T9.15 is published with the release. |

## <a id="demo"></a>📽️ Demo

A [platform engineer](../../../01-users/personas/u04-platform-engineer.md) shows, on clean virtual machines of Windows, macOS and Linux:

1. **Every channel.** `uv tool install harness-scaffold` and `pipx install harness-scaffold`, `brew install` of the tap, `winget install` and `scoop install` of the manifests, and the install script (`curl ... | sh` on macOS and Linux, the PowerShell one-liner on Windows). Each ends with `hscaffold --version` printing `1.0.0`.
2. **The checksum.** The install script stops on a tampered binary, with its message.
3. **A first project.** `hscaffold init` sets up a sample project, then `hscaffold doctor` passes.
4. **The documentation.** The site opens at its address, the manual chapter of `init` shows the commands just used, and the guide to write an adapter is one click away.
5. **The head-to-head.** The script runs on the two sample projects and prints the scores of the engine, BMAD and OpenSpec for every criterion that can be built.
6. **The release.** The GitHub release page of 1.0 lists the binaries and `SHA256SUMS`, and the changelog.

The channel names and addresses are those of the decisions: the exact tap and bucket names are decided with T9.03 and T9.04 (Proposed).

## <a id="exit"></a>🚪 Exit criteria

**Distribution**

- [ ] Each of the five channels of [D17](../../../06-decisions/distribution/d17-install-channels.md) installs a working `hscaffold` on a clean machine of Windows, macOS and Linux, where the channel exists for that system.
- [ ] One tag produces every channel through one pipeline, and its dry run publishes nothing.
- [ ] `SHA256SUMS` covers every artefact, and the install scripts refuse a tampered one.
- [ ] Signing is done as [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) decides, or the release notes say which artefacts are unsigned.
- [ ] No release artefact, log or page holds a credential.

**Documentation**

- [ ] The README has the shape of SimpleERP's, with the owner's logo.
- [ ] The manual covers every command of `hscaffold --help`, and the commands it shows run in tests.
- [ ] The technical documentation and the two guides exist, and the guides' sample pack and adapter pass `tests/contract/`.
- [ ] `mkdocs build --strict` passes, and the site is published at each release.

**Release**

- [ ] The head-to-head of T9.15 passes: on every criterion that can be built, the engine scores at least as high as BMAD and OpenSpec, or the gap is listed (D46).
- [ ] The telemetry is off by default and sends nothing until the person turns it on (D50), and the marketplace plugin installs the engine and its skills.
- [ ] The `1.0.0` tag, release, changelog and notes exist.
- [ ] CI is green on Windows, macOS and Linux for the release commit.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases.** P6 (the release flow that makes 1.0), P7 (the `adopt` command to document and test) and P8 (the `qa` commands to document). The packaging channels need only the adapters of P4, and a ticket of P9 starts as soon as its own prerequisites are merged ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)). The head-to-head scores the additions of P3 to P7. P0 gave the first frozen binary and the documentation skeleton.

**Decisions.** [D17](../../../06-decisions/distribution/d17-install-channels.md), [D18](../../../06-decisions/distribution/d18-mkdocs-material-site.md), [D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md), [D8](../../../06-decisions/vision/d8-apache-2-licence.md).

**Open questions.** [Q1](../../../07-questions/q1-minimum-python-version.md) (Python versions of the PyPI package), [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md) (signing), [Q5](../../../07-questions/q5-telemetry.md) (telemetry, which the manual must state either way), [Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows, documented once answered).

**What P9 hands to the next phase**

| Phase | Takes from P9 |
| --- | --- |
| P10 SimpleERP on Harness-Scaffold | The published 1.0 that SimpleERP installs and pins, by the channel its CI uses, and the documentation its maintainer follows |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Unsigned binaries are blocked by macOS or Windows | Users cannot run them | The decision is [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md). Until then the notes say it, and the PyPI, Homebrew and Scoop channels remain |
| A frozen binary misses a pack or an adapter | A command works from source and fails installed | The T9.01 test runs `init` from the binary on the three systems |
| A channel breaks after the release | Users on one platform are stuck | The dry run and the install smoke tests on clean machines come before any publishing |
| The owner's logo is late | T9.11 and the 1.0 README cannot close | The owner kept the proposed logo on 2026-12-28 ([D23](../../../06-decisions/distribution/d23-logo-provided-by-the-owner.md)): `assets/logo.svg` and `assets/logo-mark.svg` replace the placeholder |
| The documentation drifts from the commands | The manual lies | Its commands run in tests, and every command of `--help` must appear in it |
| A release credential leaks through a log | Package indexes or the tap are compromised | Credentials from the Git host's secret store only, and a test that greps the logs of a dry run ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/README.md)) |
| Supported Python versions are not chosen | The PyPI package may install where it cannot run | [Q1](../../../07-questions/q1-minimum-python-version.md) is asked before T9.02, and the binaries need no Python |

---

⬅️ [P8: QA persona fleet](09-p8-qa-persona-fleet.md) · ⬆️ [Up](README.md) · ➡️ [P10: SimpleERP on Harness-Scaffold](11-p10-simpleerp-on-harness-scaffold.md)
