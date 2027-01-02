🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 📦 [Distribution and documentation](README.md) › 📜 D31 Repository description and topics, battle tested on the source project

# 📜 D31 Repository description and topics, battle tested on the source project

**Status:** ✅ decided by the owner on 2026-12-03

## 🗺️ Context

An open-source tool is found through GitHub's topic pages and search, and trusted when it is proven on a real project. The harness Harness-Scaffold generalises is the one the project the engine was extracted from is built with.

## ⚖️ Options

The owner asked, on 2026-12-03, that the repository carry the topics that make it visible, among them `sdlc`, `bmad-method` and `spec-driven-development`, and that it say the tool is battle tested because it is used to build the source project. Three sets of 20 topics were offered (a balanced mix, AI coding tools first, method and process first) and three descriptions (harness first, SDLC first, short).

## 🔑 Choice

The balanced mix of topics, and one description joining the harness-first and the SDLC-first ones, used for the repository and for the README header:

> Battle-tested AI-agent harness and full SDLC for spec-driven development, used to build the source project: requirements interview, specifications, rules, tickets run by parallel agents, review, board, GitFlow, release and a QA fleet, for Claude Code, Codex, Gemini CLI and Cursor, in any language and on any Git host.

Topics (20, GitHub's maximum): `sdlc` `bmad-method` `spec-driven-development` `ai-agents` `agentic-coding` `multi-agent` `claude-code` `codex` `gemini-cli` `cursor` `ai-coding-assistant` `context-engineering` `developer-tools` `scaffolding` `project-template` `gitflow` `code-quality` `cli` `python` `typescript`.

## 🖋️ Decided by

The owner, on 2026-12-03, after reading the first specifications.

## 🌱 Consequences

- The repository `gpbcom/harness-scaffold` does not exist yet: ticket T0.01 of [P0](../../00-vision/roadmap/phases/01-p0-foundations.md) creates it once the owner confirms ([D4](../vision/d4-new-github-repository.md)), and sets the description and the topics. Nothing is pushed before.
- The description and the topics are kept in a versioned file, `.github/repository.yaml` (Proposed), which the release pipeline applies to the repository, so that the GitHub page follows the file.
- The README header says the tool is battle tested on the source project ([REQ-T11-01](../../03-technical/t11-documentation/README.md)), and the [vision](../../00-vision/README.md) says why.
- `bmad-method` is a topic for discoverability: Harness-Scaffold does not implement the BMAD Method.

## 🔗 Related

[T11 Documentation](../../03-technical/t11-documentation/README.md), [D18](d18-mkdocs-material-site.md), [D23](d23-logo-provided-by-the-owner.md)

---

⬅️ [D23 The logo is provided by the owner](d23-logo-provided-by-the-owner.md) · ⬆️ [Up](README.md) · ➡️ [D51 The repository goes public once P5 is done](d51-the-repository-goes-public-once-p5-is-done.md)
