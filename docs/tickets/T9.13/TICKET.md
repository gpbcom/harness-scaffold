# 🎫 T9.13: A plugin in the AI coding tools' marketplaces

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.13](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed length or dates: the scripts, the trust checks and the one pipeline, with the technical documentation, the marketplace plugin and the head-to-head.
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline.

## 🔭 What it delivers

- The plugin for the marketplaces of Claude Code and Codex, in `packaging/marketplaces/`, one plugin for each marketplace, built from the engine's own skills, as [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) says: "a plugin in the Claude Code and Codex marketplaces that installs the engine and its skills".
- The install of the engine from the PyPI package of [T9.02](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23), and of its skills ([T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)), through a package manager the person already has and after asking for their confirmation (Proposed), as [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) says.
- The check of each plugin with each tool's own plugin check, where the tool has one, as [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) says: "`packaging/marketplaces/` builds each plugin and runs each tool's own check where it exists".

## 📚 Features, use cases and business rules

- [📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md): the requirement this ticket delivers, "a plugin in the Claude Code and Codex marketplaces that installs the engine and its skills".
- [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): the skills the plugin is built from, "the engine must render a skill in each AI coding tool chosen in `ai-tools`".
- [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md): every harness command is a skill, run from the tool's chat.
- [📜 D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md): lists "A plugin in the AI coding tools' marketplaces" in the scope of V2.
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): "V2 adds safety and choice. It never changes today's behaviour."
- [📜 D17](../../specs/06-decisions/distribution/d17-install-channels.md): the install channels, which stay beside the plugin.

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): `hscaffold` installs with "a plugin in the Claude Code and Codex marketplaces" beside the other channels.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#tree): `packaging/` holds the packaging of the channels (T10).

## 🖥️ Screens touched

- ➖ No screen: the ticket builds a plugin under `packaging/marketplaces/`, and changes no front end.

## 📊 Budgets touched

- [🎚️ Maintainability](../../specs/05-non-functional/maintainability.md#measure): NFR-MAINT-10, what V2 adds keeps today's behaviour, and no test that passed before the ticket fails after it.

## ☑️ Acceptance criteria

1. **Given** the plugins built in `packaging/marketplaces/`, **when** the marketplaces' own validators run, where the tool has one, **then** the manifests of each plugin pass. ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md))
2. **Given** a release, **when** the plugins are built, **then** there is one plugin for Claude Code and one for Codex, each built from the engine's own skills (Proposed: in the format each marketplace documents, to be confirmed before the build). ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md), [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
3. **Given** a clean machine, **when** the plugin is installed, **then** `hscaffold --version` works and the skills of the project are there. ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md))
4. **Given** a person who installs the plugin, **when** it runs, **then** it installs the skills and the engine through a package manager the person already has, only after asking for their confirmation (Proposed). ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md))
5. **Given** a plugin, **when** it is built, **then** its version is the engine's. ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md))
6. **Given** a person who never uses the plugin, or who installs the engine by another channel, **when** they run the engine, **then** they see no change, and the existing tests pass as they are. ([📌 REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md), [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))

## 🚫 Out of scope

- The PyPI package the plugin installs the engine from, see [T9.02](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- The skills of the harness commands and their rendering for each AI coding tool, see [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The checksums and signing of the release artefacts, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The one release pipeline and its publishing steps, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).

## 🧐 Assumptions

- The format of each marketplace's plugin and manifest is not settled: [REQ-T10-08](../../specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) marks it "(Proposed: the format each marketplace documents, to be confirmed before the build)". The plan confirms each format before building, and records what it could not confirm.
- The confirmation before the install is "(Proposed)" in the requirement. It is kept, as the most conservative option.
- Publishing is not done by this ticket: REQ-T10-08 asks the release pipeline to publish the plugin with the other channels, but the roadmap gives this ticket only `packaging/marketplaces/` and its prerequisites do not include T9.06 or T9.07. The plugin is built and checked here, nothing is submitted to a marketplace, and no specification names the ticket that wires the publication and the checksum of the plugin.
- "The skills of the project" (roadmap) is read as the engine's own harness command skills of REQ-T13-10, rendered for the tool that installs the plugin.
- The roadmap installs the engine from the PyPI package, and the requirement through "a package manager the person already has". Both are read together: the PyPI package of T9.02, installed with a Python package tool the person already has. What happens when the person has none is not specified.
- Which tool's plugin check exists is not stated. Where a tool has none, the manifest is checked against its documented format only.
- The operating systems of the "clean machine" are not stated for this ticket. NFR-PLAT-01 asks for the same behaviour on Windows, macOS and Linux, so no system is left out on purpose.
