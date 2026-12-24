<p align="center">
  <h1 align="center">🛒 <code>packaging/marketplaces/</code></h1>
</p>

<p align="center">
  <img alt="Marketplaces: Claude Code and Codex" src="https://img.shields.io/badge/marketplaces-Claude%20Code%20%7C%20Codex-555555">
  <img alt="Install: uv or pipx" src="https://img.shields.io/badge/install-uv%20%7C%20pipx-DE5FE9">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The marketplace plugins</b> of <b>Harness-Scaffold</b> let a person find the engine where they already look for
  AI coding tools. One <b>plugin</b> for Claude Code and one for Codex install the <code>hscaffold</code> command, with
  its <b>command skills</b>, through a package manager the person already has, and only after they confirm.
</p>

> [!NOTE]
> **Status:** the plugin builder, the plugin checker, their tool layouts and their tests are built. The format of each
> marketplace is **Proposed**, and the Codex layout in particular is still to be confirmed
> ([REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)).
> Publishing the plugins to the marketplaces, the checksum of the plugin and its step in the release pipeline's dry run
> are not built here: they wait for the release pipeline (T9.07) and the checksums (T9.06).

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

This folder builds the plugin of each AI coding tool that has a marketplace, and checks the plugin against the format
the tool documents. A plugin is a folder of skills and a manifest that the tool installs from its marketplace. The
plugins are built from the command skills of the engine, which are the same skills the engine writes into a project
([REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md),
[D40](../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).

The marketplaces are one of the install channels of [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
A plugin installs the engine itself, from PyPI, and does not replace the other channels: a person who installs the
engine by another channel gets the same behaviour as before ([D47](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
The scope of the second version is set by [D46](../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
The folder sits in the [repository layout](../../docs/specs/03-technical/repository-layout.md) beside the other
packaging scripts.

| Delivers | Specification |
| --- | --- |
| A plugin in the Claude Code and Codex marketplaces, built from the engine's skills | [REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) |
| The command skills each plugin carries | [REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The install channels the plugins are one of | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The whole distribution technical capability | [T10](../../docs/specs/03-technical/t10-distribution/README.md) |

## 💼 Business logic

- **The harness where people look for tools.** A person who browses the Claude Code or the Codex marketplace finds
  Harness-Scaffold there and installs it from the tool they already use ([REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)).
- **The same skills everywhere.** The plugin carries the engine's own command skills, so a command reads the same
  whichever channel installed the engine ([REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- **One version.** The plugin's version is the engine's version, read from `pyproject.toml`, so a plugin and the
  engine it installs always match.
- **Nothing installed without a yes.** The install skill of the plugin asks the person to confirm in the chat before it
  runs any command, and installs nothing when neither `uv` nor `pipx` is on the path. This is **Proposed**
  ([REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)).
- **Checked before it is shipped.** Each plugin passes the documented-format check of this folder, and the tool's own
  plugin check where the tool has one.

## ⚙️ How it works

```mermaid
flowchart LR
    pyproject[(pyproject.toml, the version)] --> plugin[plugin.py: MarketplacePlugin]
    skills[(command skill templates)] --> plugin
    tools[(tools.json, the layouts)] --> plugin
    template[(install.md.template)] --> plugin
    plugin --> build[(build/marketplaces/claude-code and codex)]
    build --> check[check.py: PluginCheck]
    check --> own{claude plugin validate on the path?}
    own -->|yes| run[the tool's own check]
    own -->|no| documented[documented format only]
```

1. **The version is read.** `MarketplacePlugin.version_of()` reads the `version` of `pyproject.toml`, so the plugin
   carries the engine's version ([`plugin.py`](plugin.py)).
2. **The tools are listed.** `tools.json` names the two tools, `claude-code` and `codex`. Each has its layout: where the
   catalogue, the manifest and the skills go, and the validator command, if the tool has one. Claude Code has
   `claude plugin validate`. Codex has no known check of its own, so its validator is empty.
3. **The skills are filled.** `MarketplacePlugin.skills()` reads the command skill templates of the engine and fills
   the project name placeholder. A skill whose front matter names another skill, or that keeps a placeholder, stops the
   build.
4. **The install skill is written.** `MarketplacePlugin._install_skill()` fills `install.md.template` as the
   `hscaffold-install` skill. It asks the person to confirm before it runs `uv tool install` or `pipx install` of the
   engine's version, and installs nothing when neither tool is on the path.
5. **The manifest and the catalogue are written.** `MarketplacePlugin.manifest()` and `catalogue()` make the plugin's
   manifest and the marketplace catalogue, each a Pydantic model of
   [`src/hscaffold/model/core/packaging/marketplace/`](../../src/hscaffold/model/core/packaging/marketplace/), written
   to JSON with `model_dump()`.
6. **The plugin is written.** `MarketplacePlugin.write()` writes each tool's plugin to `build/marketplaces/<tool>/`.
   Running it again on the same inputs writes the same bytes.
7. **The plugin is checked.** `PluginCheck` reads each built manifest, catalogue and skill, and checks them against the
   documented format. It runs the tool's own check only for a plugin without problems, and only when the validator's
   program is on the path ([`check.py`](check.py)).

The scripts run in the project's environment, so the models of `hscaffold` are imported:
`uv run --locked --no-dev python packaging/marketplaces/plugin.py`. Their environment variables are:

| Variable | Does |
| --- | --- |
| `HSCAFFOLD_PYPROJECT` | The project file the version is read from, `pyproject.toml` by default |
| `HSCAFFOLD_SKILLS_FOLDER` | The folder of the command skill templates, `src/hscaffold/conf/templates/adapter/ai/command` by default |
| `HSCAFFOLD_MARKETPLACE_FOLDER` | The folder of the plugins, `build/marketplaces` by default |

The exit codes of `plugin.py` are `0` when every plugin is written, and `1` when an input is missing or invalid. The
exit codes of `check.py` are `0` when every plugin passes, `1` when one fails or an input cannot be read, and `2` when
the marketplace folder does not exist. Both scripts log to the standard error, so their standard output holds the
answer alone.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
marketplaces/
├── README.md                    # This page
├── plugin.py                    # MarketplacePlugin: builds the plugin of each tool in build/marketplaces/
├── check.py                     # PluginCheck: checks the built plugins against the documented format
├── tools.json                   # The layout of each tool: catalogue, manifest, skills and validator
└── install.md.template          # Template of the hscaffold-install skill, filled with the version
```

## 🚀 Usage

Build the plugins from the repository root, then check them:

```bash
uv run --locked --no-dev python packaging/marketplaces/plugin.py
uv run --locked --no-dev python packaging/marketplaces/check.py
```

The first command prints the folder of each plugin. The second prints one line per tool, `passed` or the problems
found. A person who installs the plugin is asked to confirm before the engine is installed, in the chat, by the
`hscaffold-install` skill.

## ✅ Testing

The builder and the checker are tested with:

```bash
uv run pytest tests/packaging/marketplace -n 2
```

The tests cover the build, the checks and the install skill. Publishing the plugins and their checksum are not tested
here, because they are not built yet (T9.06, T9.07).

## 📖 Related documentation

- [T10, distribution](../../docs/specs/03-technical/t10-distribution/README.md), and its requirement
  [REQ-T10-08, a plugin in the AI coding tools' marketplaces](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md).
- [REQ-T13-10, every harness command is a skill of each AI coding tool](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md),
  and [D40, every harness command is a skill](../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).
- [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md),
  [D46, scope of v2 and the head-to-head](../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
  and [D47, v2 keeps today's behaviour and asks when in doubt](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
- [The packaging folder](../README.md), with the other channels.

<p align="center"><sub>Part of <a href="../README.md">packaging</a>, Harness-Scaffold · Apache-2.0</sub></p>
