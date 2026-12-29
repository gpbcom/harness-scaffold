🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-11 No level weakens a control, and a locked key stays locked

# 📏 BR-F3-11 No level weakens a control, and a locked key stays locked

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The levels apply in this order, each over the one before: the engine's defaults, the company configuration, the project, then the person's variant on their own tickets; a lower level wins over a higher one, but never on a key the company locked, and no level, nor any pack, override or variant at any level, removes or weakens one of the person's controls or makes an action reserved to a person available to an agent.

## 💭 Why

The owner decided that a company or personal level can never weaken the controls of [BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) or a person-only action ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)), and that a company may lock what its projects may not change ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)). With four levels, a single statement of the order and of its limits keeps each level's pages from saying it differently.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The company sets `orchestrator.max-agents: 6`, the project `4` | `4` |
| The company locks `rules.packs`, the project adds a rule pack | Refused, naming the key and the company source |
| The company's override of the planner, the project's `extend` override of it | The project's text appended to the company's result |
| The person's variant of the reviewer's brief on their own claimed ticket | Applied, listed in `PLAN.md` ([REQ-T01-14](../../../03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)) |
| The same variant on a colleague's ticket | Not applied |
| A company configuration that turns the plan approval off | Refused: the plan approval is not a key |
| A personal workflow pack without the code review step | Refused ([BR-F5-12](../../f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)) |
| A company pack that adds a gate | Allowed: a level may add a check |
| A personal setting above the project's limit | Refused, as today ([E-F9-05](../../f09-team-collaboration/data/e-f9-05-personal-settings.md)) |

## 📍 Applies to

[UC-F3-02](../use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [UC-F3-08](../use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), [UC-F3-10](../use-cases/uc-f3-10-propose-an-override-upwards.md), [UC-F5-12](../../f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), [E-F3-02](../data/e-f3-02-override.md), [E-F3-04](../data/e-f3-04-pack-pin-and-lock.md), [E-F9-05](../../f09-team-collaboration/data/e-f9-05-personal-settings.md), [REQ-T01-13](../../../03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md).

## 🚧 Exceptions

None. The global scope of an AI coding tool keeps its own rule: a project file wins over a global file of the same name ([BR-F3-04](br-f3-04-a-project-file-wins-over-the-global-file-of-the-same-name.md)).

## 🎛️ Configurable

Which keys the company locks is the company's choice, in its `locked` list. The order of the levels and the protection of the controls cannot be changed.

## ❓ Open questions

None.

---

⬅️ [BR-F3-10 An overridden managed file is merged three ways](br-f3-10-an-overridden-managed-file-is-merged-three-ways.md) · ⬆️ [Up](README.md)
