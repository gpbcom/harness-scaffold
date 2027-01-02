🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-05 Settings of the agents in CI

# 📌 REQ-T13-05 Settings of the agents in CI

**Status:** ✅ specified

## 🗣️ Statement

For runs in CI, the adapter must write a separate settings file that adds the `guard-role` hook and a deny list of the actions no agent role may take, so that an agent in CI acts only as its role ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 💭 Why

In CI nobody watches the agent, and the token it runs with can do more than its role needs. The source project's `.claude/ci/settings.json` runs `guard_role.py` before every tool call and denies twelve commands: merging a pull request or a branch, marking a pull request ready, moving a board card, deleting a label, starting a workflow, creating a release, and applying or destroying with Kubernetes, Helm or Terraform.

## ☑️ Acceptance criteria

1. Given the CI pipeline, when it starts an agent, then the tool is started with the CI settings file (for Claude Code, `claude --settings <file>`), and a local session never loads it.
2. Given an agent role and its list of tools, kept in `orchestrator.ci-roles` (the answer to [TT-16](../../../02-functional/f11-requirements-interview/question-catalogue.md#tt-16)), when the agent calls a tool outside the list, then `guard-role` refuses and names the role and the tool.
3. Given any role, when an agent runs a command of the CI deny list, then it is refused.
4. Given a tool with no settings file for CI, when the pipeline is generated, then the lack is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) and the role's limits are passed on the command line where the tool allows it.
5. Given each supported tool that can run in CI, when an agent of a role calls a tool outside its list or runs a command of the deny list, then it is refused: by the role guard of the tool's own CI settings or hooks where it reads them, and otherwise by the engine, which checks the run's commands and changes against the role before anything of the run is kept ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md), [D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 📊 Measure

Commands of the CI deny list that an agent in CI can run: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md).

## 🧪 Tests

Recorded tool calls of each role sent to `guard-role`; the generated pipeline checked to start the agent with the CI settings; a denied command refused in a CI-mode run with a stand-in executable.

## ❓ Open questions

None.

---

⬅️ [REQ-T13-04 Personal settings are never written into the project](req-t13-04-personal-settings-are-never-written-into-the-project.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-06 The status line](req-t13-06-the-status-line.md)
