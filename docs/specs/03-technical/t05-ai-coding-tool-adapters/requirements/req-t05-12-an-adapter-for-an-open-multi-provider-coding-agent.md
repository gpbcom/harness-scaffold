🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T05-12 An adapter for an open, multi-provider coding agent

# 📌 REQ-T05-12 An adapter for an open, multi-provider coding agent

**Status:** ✅ specified

## 🗣️ Statement

The engine must have a sixth AI coding tool adapter that drives an open coding agent run headless, so that the packs run on any provider's API and on local models with no change to the workflow.

## 💭 Why

The five adapters reach three providers, and the engine must not stop there ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). One adapter for an open agent that talks to many providers reaches the rest. It drives OpenCode, the owner's answer to [Q17](../../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md).

## ☑️ Acceptance criteria

1. Given OpenCode, the open agent chosen in [Q17](../../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md), when the adapter is registered, then it implements [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) and passes the contract suite of `tests/contract/ai/`.
2. Given a provider's API or a local model, when `ai-tools` and `catalogues` name it, then the adapter builds the headless command for each tier and level of that provider's catalogue ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)).
3. Given the packs `default`, `quick` and `thorough`, when they run through the adapter's stand-in executable, then they pass as on the other adapters ([REQ-T05-09](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)).
4. Given a capability the open agent lacks, when the harness is installed, then the lack is reported with what replaces it ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. Given the agent's own sign-in or key, when the adapter runs it, then the engine writes no credential into `harness.yaml`, a file or a log ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. Given a project that sets none of the new keys, when it runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Contract tests passed: all of [I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md). Workflow changes needed to use another provider: 0.

## 🚦 Priority

Should. [Q17](../../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md) is answered: OpenCode.

## 🔗 Capabilities served

[T6 Orchestrator](../../../03-technical/t06-orchestrator/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md).

## 🧪 Tests

The contract suite and the adapter's own tests, with a stand-in executable of OpenCode, a temporary project and a temporary home folder, on the three systems ([P5](../../../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md), ticket T5.26).

## ❓ Open questions

None: [Q17](../../../07-questions/q17-open-multi-provider-coding-agent-of-the-sixth-adapter.md), which open agent the adapter drives, is answered: OpenCode.

---

⬅️ [REQ-T05-11 A common layer for any AI coding tool](req-t05-11-a-common-layer-for-any-ai-coding-tool.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T05-13 The desktop capabilities of the adapters, each lack reported](req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)
