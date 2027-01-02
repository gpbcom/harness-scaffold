# 🧭 Harness-Scaffold: decisions of the founding interview

**Date:** 2026-12-03. **Status:** decided by the owner, the input of the specifications and roadmap to write next.

Harness-Scaffold generalises the Claude Code harness of the source project (`.claude/`, `<project>_harness`, its rules, agents,
skills, workflows and hooks) so that any team can use it, whatever its programming languages, Git host, project
management tool and AI coding tool. Once it is finished, the project the engine was extracted from uses it.

## 🏗️ Shape of the tool

| Topic | Decision |
| --- | --- |
| Relationship with the source project | **An engine library plus generated configuration.** The generic Python of `<project>_harness` (checks, tickets, plans, board, retro-specs...) becomes an installable engine. Each project holds only the thin files generated from templates: agents, skills, rules, hooks, CI. The source project then deletes `<project>_harness` and depends on the engine |
| Language of the tool | **Python**, with **rich** for the terminal graphics and progress bars and **Typer** for the commands |
| Repository | A new open-source repository, **`gpbcom/harness-scaffold`**, cloned at `/home/guillaume/Documents/Projects/Others/harness-scaffold`. Nothing is pushed to GitHub before the owner confirms it |
| Name | Package **`harness-scaffold`**, command **`hscaffold`** (`hscaffold init`, `hscaffold adopt`, `hscaffold upgrade`) |
| Licence | **Apache-2.0** (the source project itself stays AGPL-3.0) |
| Own coding rules | **The source project's `AGENT.md`**: one class per file, five files per folder, Google docstrings, banners, sync before async, typing and logging rules, `SE` exceptions, all enforced by convention tests. They are also the rules its Python language pack ships |

## 🧩 What it adapts to

| Axis | First release | Later |
| --- | --- | --- |
| Programming languages | **Python and JavaScript/TypeScript**, as **language packs**: one pluggable pack per language, holding its rules, skills, agents' instructions, checks and skeleton | Go and Rust, through the same pack interface |
| Tooling per pack | **One default each**: Python = uv, ruff, mypy, pytest. TypeScript = pnpm, Vite, ESLint, Prettier, Vitest, Playwright | Variants (Poetry, npm, Jest...) added to a pack |
| Git hosts | **GitHub, GitLab, Bitbucket, and plain Git** (no hosting features) | Others, through the documented adapter interface |
| Project management | **GitHub Projects, Jira, GitLab issues and boards** | Others, through the adapter interface |
| AI coding tools | **Claude Code, Codex, Gemini CLI, Cursor** (Claude Code and Codex first) | Others, through the adapter interface |

## ⚙️ How it works

- **Orchestration by the engine.** The Python engine runs the task graph itself (plan, waves, worktrees, hand-offs,
  verification, review) and starts each agent through the AI tool's headless mode (`claude -p`, `codex exec`,
  `gemini -p`...), with each tool's model and tool limits. The behaviour is the same for every AI tool, and the
  workflows become engine code tested once, instead of Claude Code workflow scripts.
- **Project or global setup of the AI tool.** For Claude Code and Gemini CLI (and every adapter that supports it),
  the team chooses where the harness is installed, in the wizard or in `harness.yaml`:
  - **project** scope: in the repository (`.claude/`, `CLAUDE.md`, `.gemini/`, `GEMINI.md`), versioned with the code
    and shared by the whole team;
  - **global** scope: in the user's own configuration (`~/.claude/`, `~/.gemini/`), so that its agents, skills and
    rules serve every project of that user.

  Each adapter declares the scopes it supports and where each kind of file goes in each. What only makes sense in one
  repository (its specifications, its rule index, hooks that call its scripts, its CI) always stays in the project. A
  project file overrides the global one of the same name, and `upgrade` and `uninstall` act on the scope they are
  given.
- **Upgrades: managed files plus overrides.** The files the tool generates belong to it, and `hscaffold upgrade`
  writes them again. Teams customise through the configuration and an overrides folder, which is merged in, so an
  upgrade never loses their changes. A check fails CI when a generated file was edited by hand.
- **Credentials** for Jira, GitLab, Bitbucket and the GitHub API live in the **OS keyring** (Keychain, Windows
  Credential Manager, Secret Service), can be overridden by **environment variables** in CI, and are never written to
  the configuration or the logs.

## 📦 Modules of the first release

1. **Tickets, plan and run:** roadmap tickets, `TICKET.md` and `PLAN.md`, the task graph in waves, worktrees and
   hand-offs, verifier, reviewer, one commit per ticket, the done check.
2. **Specs and retro-specs:** the specification format of one page per item with its templates and IDs, the spec
   checks, and the retro-specs mechanism (the source project's TKT-34).
3. **Board, GitFlow and release:** the board sync, GitFlow branches with automerge pull requests, and the release
   with its changelog and notes.
4. **Rules and enforcement:** the rule index and pages, `enforcement.json`, the convention tests, the hooks (format
   and check on edit), the progress reports and the efficiency reports.
5. **QA persona fleet:** a generic module (personas from the specifications, black-box runs, deterministic verdicts,
   reports), designed from `qa/docs/<PROJECT>-QA-FLEET.md`. The source project's QA phases Q1 to Q11 are built on it rather
   than in `qa/`.

## 🖥️ Usage

- **Empty project:** `hscaffold init` creates the harness **and the project's skeleton** for its languages: layout,
  package manager, linters, test runner, CI pipeline, a README in the shape of the source project's, and the specifications
  folder with its templates.
- **Existing project:** `hscaffold adopt` extracts the rules already there, from four sources:
  - the AI-tool instructions (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/`, `.codex/`);
  - the linter and formatter configuration (ruff, mypy, ESLint, Prettier, tsconfig...), each enforced setting a rule
    with its enforcer;
  - CI, pre-commit and Git hooks, CODEOWNERS and branch protection;
  - the code conventions an agent infers from the code, proposed as rules marked "(Proposed)" for the team to confirm.
- **Wizard and configuration file, equal paths:** a guided rich wizard asks for the languages, Git host, project
  management tool, AI tools and modules, shows a summary to confirm, then runs each step with its progress bar. Every
  answer is saved to `harness.yaml`, and `hscaffold init --config harness.yaml` replays the same setup with no
  question, in CI too.

## 🚀 Installation

| Channel | For |
| --- | --- |
| **cx_Freeze binaries** attached to every GitHub release | Windows, macOS and Linux, with no Python needed |
| **PyPI** (`uv tool install harness-scaffold`, `pipx install harness-scaffold`) | Teams that already have Python |
| **Homebrew** tap | macOS and Linux |
| **winget** manifest and **Scoop** bucket | Windows |
| **Install scripts** (`curl ... \| sh`, a PowerShell one-liner) | Downloads the right binary for the platform |

## 📖 Open source and documentation

- A professional `README.md` in the shape of the source project's, with the custom logo **the owner provides** (a placeholder
  until then).
- The technical documentation and the user manual, in Markdown in `docs/`, published as a **MkDocs Material** site on
  GitHub Pages at each release.

## ➡️ Next step

Write Harness-Scaffold's **specifications and phased roadmap in the source project's own format** (vision, features, use cases,
business rules, decisions, roadmap phases with their tickets) in this repository, for the owner to review before any
code is written. The last phase moves the source project onto the engine.

Done on 2026-12-03: [the specifications](specs/README.md) and [the roadmap](specs/00-vision/roadmap/README.md).
