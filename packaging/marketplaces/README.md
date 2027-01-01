<p align="center">
  <h1 align="center">🛒 <code>packaging/marketplaces/</code></h1>
</p>

<p align="center">
  <img alt="Marketplaces: one bundle for Claude Desktop, Claude Code, ChatGPT and Codex" src="https://img.shields.io/badge/marketplaces-Claude%20%7C%20ChatGPT%20%7C%20Codex-555555">
  <img alt="Install: uv or pipx" src="https://img.shields.io/badge/install-uv%20%7C%20pipx-DE5FE9">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The marketplace bundle</b> of <b>Harness-Scaffold</b> lets a person find the engine where they already look for AI
  tools. One <b>plugin</b>, built once from one catalogue, serves Claude Desktop, Claude Code, the ChatGPT desktop app
  and Codex. Its two <b>skills</b> install the <code>hscaffold</code> command through a package manager the person
  already has, and set the project up, only after they confirm.
</p>

> [!NOTE]
> **Status:** the bundle builder, the bundle checker, the install and setup skills, the installer script and their
> tests are built. The format of each marketplace is **Proposed**, and Codex's layout in particular is still to be
> confirmed ([REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md),
> [REQ-T10-09](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)).
> Out of scope here: the MCP server the plugin points to, which is T9.35; publishing the bundle and installing it in
> each app, which is T9.70; and Codex's own check, which has no validator yet and stays **Proposed**.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder builds the one plugin of the marketplaces, writes it in the layout of each tool that reads it, and checks
it against the format each tool documents. The bundle is a single folder, `build/marketplaces/hscaffold/`, with two
manifests, two MCP files and two skills. Claude Code and Codex read it through their own catalogue and manifest; Claude
Desktop and the ChatGPT desktop app take the same plugin
([REQ-T10-09](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md),
[D60](../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).

The bundle carries no hook, no `bin/` folder and no command skill. The command skills of the engine are written into
each project by the engine itself, as the same skills of each AI coding tool
([REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md),
[D40](../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).
The setup skill sets a project up from the chat, and asks before it writes anything
([REQ-T13-11](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md),
[D49](../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).

The marketplaces are one of the install channels of [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
A plugin installs the engine itself, from its wheel, and does not replace the other channels: a person who installs the
engine by another channel gets the same behaviour as before ([D47](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
The scope of the second version is set by [D46](../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).
The folder sits in the [repository layout](../../docs/specs/03-technical/repository-layout.md) beside the other
packaging scripts.

| Delivers | Specification |
| --- | --- |
| One plugin bundle for Claude Desktop, Claude Code, the ChatGPT desktop app and Codex | [REQ-T10-09](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md) |
| The plugin in the Claude Code and Codex marketplaces, built from the engine's skills | [REQ-T10-08](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md) |
| The setup skill that installs and sets up the engine from the app | [REQ-T13-11](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md) |
| The command skills the engine writes into a project | [REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) |
| The install channels the plugin is one of | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |
| The whole distribution technical capability | [T10](../../docs/specs/03-technical/t10-distribution/README.md) |

## 💼 Business logic

- **The harness where people look for tools.** A person who browses the Claude, ChatGPT or Codex marketplace finds
  Harness-Scaffold there and installs it from the app they already use
  ([REQ-T10-09](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md)).
- **One bundle, four apps.** One plugin, built from one catalogue, serves every app, so a fix to the bundle reaches
  each of them at once, and no app gets its own copy to keep in step.
- **The same skills everywhere.** The plugin carries the engine's own skills, so a command reads the same whichever
  channel installed the engine ([REQ-T13-10](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- **One version.** The bundle's version is the engine's version, read from `pyproject.toml`, so a plugin and the engine
  it installs always match.
- **The wheel is checked before it is installed.** The bundle carries the SHA-256 of the engine's wheel, read from the
  release's `SHA256SUMS`. The installer refuses a wheel whose digest differs, and installs nothing.
- **Nothing installed or written without a yes.** The install skill asks the person to confirm in the chat before it
  runs any command, and installs nothing when neither `uv` nor `pipx` is on the path. The setup skill shows a preview
  and writes nothing until the person approves it ([D49](../../docs/specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- **Checked before it is shipped.** The bundle passes the documented-format check of this folder, and the tool's own
  plugin check where the tool has one.

## ⚙️ How it works

```mermaid
flowchart LR
    pyproject[(pyproject.toml, the version)] --> plugin[plugin.py: MarketplacePlugin]
    checksums[(release/SHA256SUMS, the wheel's digest)] --> plugin
    tools[(tools.json, the layouts)] --> plugin
    templates[(setup and install templates)] --> plugin
    wheel[(wheel.py, the installer)] --> plugin
    engine[(ENGINE_FILES, the engine files the installer needs)] --> plugin
    plugin --> bundle[(build/marketplaces/hscaffold)]
    bundle --> install[hscaffold-install: scripts/ with wheel.py and hscaffold/]
    install --> download[PackageDownload: the wheel]
    install --> process[PackagingProcess: uv tool install or pipx install]
    bundle --> check[check.py: PluginCheck]
    check --> own{claude plugin validate on the path?}
    own -->|yes| run[the tool's own check]
    own -->|no| documented[documented format only]
```

1. **The version and the digest are read.** `MarketplacePlugin.version_of()` reads the `version` of `pyproject.toml`,
   and `MarketplacePlugin.checksum()` reads the SHA-256 of the wheel from `release/SHA256SUMS`, the file named by
   `HSCAFFOLD_CHECKSUMS` ([`plugin.py`](plugin.py)).
2. **The tools are listed.** `tools.json` names two tools, `claude-code` and `codex`. Each has its layout: the
   catalogue, the manifest, the MCP file, the skills folder, the onboarding skill and the validator. Claude Code's
   catalogue is `.claude-plugin/marketplace.json`, its manifest `.claude-plugin/plugin.json` and its MCP file `.mcp.json`,
   and it has `claude plugin validate`. Codex reads `plugin.json` and `mcp.json` at the root of the plugin, names
   `skills/hscaffold-setup/SKILL.md` as its onboarding skill, and has no validator of its own.
3. **The two skills are filled.** `MarketplacePlugin.skills()` fills `install.md.template` as the `hscaffold-install`
   skill, and `setup.md.template` as the `hscaffold-setup` skill, each with the engine's version. A skill whose front
   matter names no skill, or that keeps a placeholder, stops the build.
4. **The installer is copied.** `wheel.py` goes into `skills/hscaffold-install/scripts/` beside `wheel.json`, which
   holds the distribution, the version, the wheel's name and URL, and its SHA-256
   ([`wheel.py`](wheel.py)). The engine files named by `MarketplacePlugin.ENGINE_FILES` are copied unchanged into
   `scripts/hscaffold/`, beside it, so the installer runs their runnables without the engine installed: the download
   and process runnables, their factories and the runnable bases they extend.
5. **The manifests, the MCP files and the catalogue are written.** `MarketplacePlugin.manifest()` and
   `agent_manifest()` build each tool's manifest, `servers()` its MCP file, which starts `hscaffold mcp serve`, and
   `catalogue()` the Claude Code catalogue. The servers are a list of `McpServerEntry` models (a name and its server),
   and the catalogue's owner is a `MarketplaceOwner` model, with its name; the files are written as the mapping of
   server names and the `owner` object the tools read, so their shape does not change. They are Pydantic models of
   [`src/hscaffold/model/core/packaging/marketplace/`](../../src/hscaffold/model/core/packaging/marketplace/), written to
   JSON with `model_dump()`.
6. **The bundle is written.** `MarketplacePlugin.write()` reads every input first, then replaces the earlier build in
   `build/marketplaces/`. Running it again on the same inputs writes the same bytes. The bundle holds no hook, no
   program and no command skill.
7. **The bundle is checked.** `PluginCheck.problems()` reads each tool's manifest, MCP file, catalogue and skills, and
   refuses any `hooks`, `hooks.json` or top-level `bin/` folder. It runs the tool's own check only for a plugin without
   problems, and only when the validator's program is on the path ([`check.py`](check.py)). That check is a
   `FixedCommand`, built by `FixedCommandFactory` and run by the engine without a shell, bounded by its 120 s timeout
   (`TIMEOUT_S`): its exit code decides, and its merged output is only logged. The engine runs it as the orchestrator's
   fixed command ([REQ-T06-03](../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md))
   and the exit codes and outputs stay as they were ([D47](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
8. **The installer runs only after a yes.** The install skill runs `wheel.py`. `WheelInstall.download()` builds one
   `PackageDownload` through `PackageDownloadFactory` and runs it once, into a temporary folder. It then compares the
   SHA-256 with `wheel.json`, and `WheelInstall.install()` runs the install command, `uv tool install` or
   `pipx install`, as one `PackagingProcess` built by `PackagingProcessFactory`, only when the two match. The
   temporary folder is removed whatever happens.
9. **The setup skill follows its steps.** It runs `hscaffold --version` and `hscaffold doctor`, asks the missing answers
   one at a time, shows a preview of what it will write, and changes nothing until the person says yes. A project that
   already has a `harness.yaml` goes straight to its own status command.

The scripts run in the project's environment, so the models of `hscaffold` are imported:
`uv run --locked --no-dev python packaging/marketplaces/plugin.py`. `wheel.py` is run by the install skill on the
person's machine, and still needs no installed engine: it imports only the standard library and the engine files the
bundle carries beside it in `scripts/hscaffold/`.

## 🕸️ Code graph

> No code graph: drawn when its phase ends (TKT-29).

## 📁 Structure

```text
marketplaces/
├── README.md                    # This page
├── plugin.py                    # MarketplacePlugin: builds the one bundle in build/marketplaces/hscaffold
├── check.py                     # PluginCheck: checks the built bundle against the documented format of each tool
├── wheel.py                     # WheelInstall: the installer the install skill runs, copied into its scripts/ folder
├── tools.json                   # The layout of each tool: catalogue, manifest, MCP file, skills, onboarding, validator
├── install.md.template          # Template of the hscaffold-install skill, filled with the version
└── setup.md.template            # Template of the hscaffold-setup skill, filled with the version
```

## 🚀 Usage

Build the bundle from the repository root, then check it:

```bash
uv run --locked --no-dev python packaging/marketplaces/plugin.py
uv run --locked --no-dev python packaging/marketplaces/check.py
```

The first command prints the folder of the bundle. The second prints one line per tool, `passed` with the result of its
own check, or the problems found. A person who installs the plugin is asked to confirm before the engine is installed,
in the chat, by the `hscaffold-install` skill; the `hscaffold-setup` skill then sets the project up, after its own
approval.

## 🔧 Configuration

| Variable | Used by | Does |
| --- | --- | --- |
| `HSCAFFOLD_PYPROJECT` | `plugin.py`, `check.py` | The project file the version is read from, `pyproject.toml` by default |
| `HSCAFFOLD_CHECKSUMS` | `plugin.py` | The checksum file of the release, read for the wheel's SHA-256, `release/SHA256SUMS` by default |
| `HSCAFFOLD_MARKETPLACE_FOLDER` | `plugin.py`, `check.py` | The folder of the bundle, `build/marketplaces` by default |

The scripts log to the standard error, so their standard output holds the answer alone.

| Script | Exit code | Meaning |
| --- | --- | --- |
| `plugin.py` | `0` | The bundle is written |
| `plugin.py` | `1` | An input is missing or invalid: the project file, the checksums, a template or a tool layout |
| `check.py` | `0` | Every tool's bundle passes, and its own check passes where it has one |
| `check.py` | `1` | A bundle fails, its own check fails, or an input cannot be read |
| `check.py` | `2` | The marketplace folder does not exist |
| `wheel.py` | `0` | The wheel is installed |
| `wheel.py` | `1` | The settings, the download or the install command fail |
| `wheel.py` | `2` | The SHA-256 of the downloaded wheel differs from the one the bundle carries; nothing is installed |
| `wheel.py` | `3` | Neither `uv` nor `pipx` is on the path; nothing is installed |

## ✅ Testing

The builder, the checker and the installer are tested with:

```bash
uv run pytest tests/packaging/marketplace -n 2
```

The tests cover the build, the checks, the install and setup skills, and the installer's refusals. Publishing the bundle,
installing it in each app and the MCP server it points to are not tested here, because they are not built yet (T9.35,
T9.70).

## 📖 Related documentation

- [T10, distribution](../../docs/specs/03-technical/t10-distribution/README.md), with its requirements
  [REQ-T10-08, a plugin in the AI coding tools' marketplaces](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-08-a-plugin-in-the-ai-coding-tools-marketplaces.md)
  and [REQ-T10-09, one plugin bundle for Claude Desktop and ChatGPT desktop](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md).
- [REQ-T13-10, every harness command is a skill of each AI coding tool](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md),
  [REQ-T13-11, a setup skill installs and sets up the engine from the app](../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md),
  and [D40, every harness command is a skill](../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).
- [D17, install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md),
  [D46, scope of v2 and the head-to-head](../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md),
  [D47, v2 keeps today's behaviour and asks when in doubt](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
  and [D60, Claude Desktop and ChatGPT desktop](../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).
- [The packaging folder](../README.md), with the other channels.

<p align="center"><sub>Part of <a href="../README.md">packaging</a>, Harness-Scaffold · Apache-2.0</sub></p>
