🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q17 The open, multi-provider coding agent of the sixth adapter

# ❓ Q17 The open, multi-provider coding agent of the sixth adapter

**Status:** ❓ open

## ❓ Question

Which open coding agent, run headless, does the sixth AI coding tool adapter drive, so that any provider's API and local models run the same workflow packs?

## 💭 Why it matters

The five adapters reach three providers: Anthropic, OpenAI and Google, with Cursor on the model its user picked. Reaching any other provider's API, or a local model, needs one more adapter, for an open, multi-provider agent ([D43](../06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T05-12](../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)). It is the same interface ([I-T05-01](../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), so neither the workflows nor their packs change. The choice names the adapter and fixes its folder. [T5.26 of P5](../00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) waits for it.

## ⚖️ Options

No option is chosen. Two candidates the owner named as examples, to be compared on a headless mode, structured output, hooks, a turn limit and the providers it reaches (Proposed):

- **OpenCode:** an open coding agent with many providers and local models.
- **Aider:** an open command-line pair programmer with many providers.

Others may be added. A candidate must run headless, return structured output, and have a licence compatible with [D8](../06-decisions/vision/d8-apache-2-licence.md).

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q16 Domains and programmes over several repositories](q16-domains-and-programmes-over-several-repositories.md) · ⬆️ [Up](README.md)
