🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎫 [F5 Tickets](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F5-13 A workflow pack names no provider, tool or model

# 📏 BR-F5-13 A workflow pack names no provider, tool or model

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A workflow pack asks for a tier (`strong`, `mid`, `light`), a reasoning level (`low`, `medium`, `high`), turn and time limits, generic tools and the capabilities a step needs, and names no provider, AI coding tool or model. `hscaffold workflow check` refuses a pack that does. The agents' instructions are neutral too, and the neutral text is the one the tests run.

## 💭 Why

A model name in a pack goes stale with each release of a provider, and a pack that names a tool cannot run on another ([D43](../../../06-decisions/technical/d43-workflows-as-provider-neutral-data.md)). The provider's own catalogue turns the generic words into its models and settings ([BR-F5-10](br-f5-10-each-agent-kind-runs-on-its-tier.md)).

## 🔎 Examples

| Case | Result |
|---|---|
| A step with `tier: strong`, `reasoning: high`, `max-turns: 40` | Accepted |
| A step that needs `headless` and `structured-output` | Accepted: the names are the capabilities of [REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) |
| A step with a model name or a provider name | Refused by `workflow check`, naming the step and the word |
| Agent instructions that name a tool's own commands | Refused: the neutral text uses the generic tool names. A variant for one model family may be added when it is measured better, and the neutral text stays the default |
| The shipped packs | Pass the same check on every release |

## 📍 Applies to

- [📝 UC-F5-12](../use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📝 UC-F3-08](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
- [🔀 FL-F5-02](../flows/fl-f5-02-run-a-ticket.md)

## 🚧 Exceptions

None.

## 🎛️ Configurable

No. A project changes provider by changing `ai-tools`, never the pack.

## ❓ Open questions

None.

---

⬅️ [BR-F5-12 No workflow pack removes the person's controls](br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) · ⬆️ [Up](README.md) · ➡️ [BR-F5-14 The plan check asks about what a plan seems to miss](br-f5-14-the-plan-check-asks-about-what-a-plan-seems-to-miss.md)
