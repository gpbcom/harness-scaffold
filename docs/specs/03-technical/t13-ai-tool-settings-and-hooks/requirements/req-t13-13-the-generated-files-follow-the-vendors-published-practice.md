🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-13 The generated files follow the vendors' published practice

# 📌 REQ-T13-13 The generated files follow the vendors' published practice

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The instruction files, skills and hooks the engine writes into a project must follow what the AI tool vendors publish for them: guard hooks that refuse when they fail, instruction files that name the project's commands and what done means, what each tool loads kept under that tool's own cap, skill descriptions that say when to use the skill, and skills with side effects that only the person can start ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The engine's runtime follows the vendors' guidance more closely than what it writes into a project. On the development branch on 2026-12-29:

- **Guards fail open.** Claude Code's documentation says that "when a hook fails or times out, Claude Code still carries out the action", and that `"onFailure": "block"` makes it block instead (<https://code.claude.com/docs/en/hooks>). The three generated `PreToolUse` guards (`guard-git`, `guard-confirm`, `guard-ownership`) have a time-out and no `onFailure`: with `hscaffold` missing from `PATH`, the Git and ownership guards let the action through. [REQ-T13-09](req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) criterion 4 already asks for it "where the tool allows it".
- **No command is named.** Both vendors call the build, test and lint commands the most useful lines of an instruction file (<https://code.claude.com/docs/en/best-practices>, <https://learn.chatgpt.com/guides/best-practices.md>). The generated `AGENTS.md` says "run the project's format and check commands" without naming them, and `CLAUDE.md` names none, though the done check knows them ([REQ-T06-12](../../../03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)).
- **Over Codex's cap.** Codex "stops adding files once the combined size reaches the limit defined by `project_doc_max_bytes` (32 KiB by default)" (<https://learn.chatgpt.com/docs/agent-configuration/agents-md>). The default session budget of [BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md) is 48,500 bytes, and the Codex and Claude Code rule layouts have no cap, so Codex can cut the rules silently. Claude Code asks for files of under 200 lines (<https://code.claude.com/docs/en/memory>).
- **Descriptions say what, not when.** A skill's description is "what the skill does and when to use it", key use case first (<https://code.claude.com/docs/en/skills>); Codex asks to "explain when to use the skill and when to skip it" (<https://learn.chatgpt.com/docs/build-skills>). The generated descriptions say only what. Claude Code also lacks the `ticket-plan` and `ticket-run` skills that [REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) asks for.
- **Side effects are not reserved.** `disable-model-invocation: true` keeps Claude from starting a skill "for workflows with side effects" (<https://code.claude.com/docs/en/skills>), and Codex's `allow_implicit_invocation: false`, under `policy` in a skill's `agents/openai.yaml`, does the same (<https://learn.chatgpt.com/docs/build-skills>). No generated skill sets either; `release` says so only in its prose.

## ☑️ Acceptance criteria

1. Given each generated guard hook that runs before a tool (`guard-git`, `guard-confirm`, `guard-ownership`, and every guard a pack or the catalogue adds), when it is written, then it is written to refuse when it fails or times out in the tool's own form (`"onFailure": "block"` for Claude Code, `failClosed` for Grok Build); a tool with no such form is a reported lack whose guarantee the Git hooks keep ([REQ-T13-09](req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
2. Given the hook contract suite (`tests/contract/hook/`), when it runs a guard whose command is missing, crashes or times out, then the action is refused on every tool that has a fail-closed form, and the test fails when a template loses the setting.
3. Given each generated instruction file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, and the rule files every session loads), when it is rendered, then it names the project's format, check and test commands from its language packs, the command that runs the done check, and what done means, in at most ten lines (Proposed); a project with a language whose pack declares no command says so in the file.
4. Given each adapter's rule layout, when it is rendered, then it has the byte cap its tool documents (32,768 bytes for everything Codex loads, Proposed until checked when the ticket starts); given the chosen tools, when `hscaffold rule check` runs, then the session budget in force is the smallest of the project's `rules.budget` and every chosen tool's cap, and a project over a cap is refused with the file, its size and the cap, never cut silently. A project with none of those tools keeps the budget of today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
5. Given Claude Code chosen, when `hscaffold doctor` runs, then a generated instruction file over 200 lines is reported as a warning with its count (Proposed).
6. Given each generated skill, when it is rendered, then its description states what it does and then "Use when ..." with its key use first, within the length the tool shows (1,536 characters for Claude Code); a test fails on a description without a "Use when" sentence.
7. Given the catalogue of harness commands ([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), when it is read, then each command says whether it has side effects outside the working copy (Proposed list: the release, publishing a branch, approving, the board's writes, pruning branches); each such skill is rendered so that only the person can start it, `disable-model-invocation: true` for Claude Code and `allow_implicit_invocation: false` for Codex, and a tool with no such setting is a reported lack.
8. Given Claude Code chosen, when its skills are rendered, then `ticket-plan` and `ticket-run` are among them, as on the other tools ([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
9. Given a project that upgrades, when the preview is shown, then it lists every generated file these criteria change, and the person's overrides of them still apply.

## 📊 Measure

Guards that let an action through when they fail, on a tool that has a fail-closed form: 0. Generated instruction files that name no command: 0. Skills without a "Use when" sentence: 0. Side-effect skills the model can start on its own, on a tool that offers the setting: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

`tests/contract/hook/` runs each guard with a missing, a crashing and a slow command on every tool's stand-in; a sample Python and TypeScript project whose instruction files are read for their commands; a rule set of 40,000 bytes refused with Codex chosen and accepted without it; every rendered skill read for its "Use when" sentence and its invocation setting. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-12 Skills for the apps' scheduled tasks](req-t13-12-skills-for-the-apps-scheduled-tasks.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-14 MCP servers are checked before they are written](req-t13-14-mcp-servers-are-checked-before-they-are-written.md)
