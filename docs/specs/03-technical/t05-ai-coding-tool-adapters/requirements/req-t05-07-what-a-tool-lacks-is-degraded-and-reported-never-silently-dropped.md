🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped

# 📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped

**Status:** ✅ specified

## 🗣️ Statement

When an AI coding tool lacks a capability of the interface, the adapter must degrade to the closest thing it can do and must report the lack, to the person, in the doctor report, the preview and the start of a run, and must never drop it silently.

## 💭 Why

The tools differ: one has no hooks, one has one model only, one has no headless mode ([Q9](../../../07-questions/q9-cursor-headless-runs.md)). A harness that silently loses a rule or a check on one tool would look the same as on the others and be weaker. The owner's decision names it ([D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)): what a tool lacks is degraded and reported.

## ☑️ Acceptance criteria

1. Given an adapter, when it is asked what it lacks, then it returns a list of lacks, each with the capability (`instructions`, `agents`, `skills`, `commands`, `hooks`, `permissions`, `headless`, `tiers`, `reasoning-levels`, `turn-limit`, `tool-limits`, `structured-output`, and the desktop ones of [REQ-T05-13](req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md): `plugin-bundle`, `mcp-client`, `notify`, `scheduled-run`, `conversation`; Proposed names), what replaces it, and a message.
2. Given a capability that an adapter neither implements nor lists as lacking, when the contract suite runs, then it fails and names the adapter and the capability.
3. Given an adapter lists a lack, when `hscaffold doctor` runs, then the report prints it and says what replaces it ([S-F3-02](../../../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)).
4. Given a tool with one model only, when the tiers are mapped, then every tier maps to it and the report says so ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
5. Given a tool with no hooks, when the harness is installed, then the engine runs the same format and check commands at the end of each agent's run instead, and the report says so.
6. Given a tool with no headless mode, when `hscaffold ticket run` is started with it, then the run does not start and the message names the tool and the lack ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).
7. Given a provider or a tool with no setting for a reasoning level, when a step asks for a level, then the level is ignored, the lack `reasoning-levels` is reported, and the tier's model alone is used ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
8. Given a tool with no turn limit, when a step has `max_turns`, then the lack `turn-limit` is reported and the engine's time limit (`timeout_s` of [I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) stands in for the turns.
9. Given a tool with no adapter, when it is chosen, then it gets the common layer and each capability the layer cannot give is listed as a lack ([REQ-T05-11](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)).
10. Given a lack for which [REQ-T05-16](req-t05-16-every-stage-works-with-every-supported-ai-tool.md) names a way to the same result, when a stage needs the capability, then the engine takes that way, and the report says the capability is replaced rather than lost ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 📊 Measure

Capabilities silently dropped: 0 on every adapter. Reports that name the lack: 100 % of the lacks of the contract suite.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md).

## 🧪 Tests

The contract suite compares the capabilities of the interface with what each adapter implements plus what it lists as lacking. The doctor report is tested with a stand-in adapter that lacks each capability in turn, on Windows, macOS and Linux.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): Cursor's headless runs.

---

⬅️ [REQ-T05-06 Project and global scopes](req-t05-06-project-and-global-scopes.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-08 Antigravity CLI](req-t05-08-antigravity-cli.md)
