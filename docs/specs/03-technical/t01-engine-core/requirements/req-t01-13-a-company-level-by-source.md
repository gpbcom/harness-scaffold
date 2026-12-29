🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › ⚙️ [T1 Engine core](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T01-13 A company level, by source

# 📌 REQ-T01-13 A company level, by source

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

`harness.yaml` must accept an optional key `extends` (Proposed) that names a **company configuration** in a Git repository at an exact version: a partial `harness.yaml` of shared keys, an overrides folder and a list of locked keys, fetched, verified and pinned in the lock like a pack, under the project's own keys and overrides, so that every repository of a company inherits its defaults from one source with no server ([D61](../../../06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).

## 💭 Why

The levels are engine, project and individual. A company is reachable only as a pack source that each project pins on its own: there is no company default that every repository inherits, no company overrides folder, and no company pins that `init` applies. [UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md) names a platform engineer who applies a company-wide override, but the only mechanism is a global overrides folder on each machine. [Q16](../../../07-questions/q16-domains-and-programmes-over-several-repositories.md) (domains and programmes over several repositories) is a larger question and stays open: this requirement needs none of it.

## ☑️ Acceptance criteria

1. Given `extends: <git-url>@<version>` in `harness.yaml` ([I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)), when any command reads the configuration, then the company configuration is read from the pack store at that version, its signature and its hash checked against the lock ([E-F3-04](../../../02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), kind `company`, Proposed), and a version that is a range or "latest" is refused.
2. Given a company configuration, when it is read, then it may hold only shared keys of `harness.yaml` (pins of packs and catalogues, `packs.index`, `rules.packs`, `orchestrator` limits and routing, `specs`, `board`, `release`, `qa`), an overrides folder, and `locked`, a list of key paths; it never holds `project`, `team` or a credential, and a key it may not hold is refused with the key and the file.
3. Given a key set by the company and by the project, when the configuration is resolved, then the project's value wins, but for a key in `locked`, which the project may not set: such a project value is refused by `hscaffold doctor` and every command that reads the configuration, naming the key and the company source ([BR-F3-11](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)).
4. Given an override in the company's overrides folder and none in the project's, when a managed file is rendered, then the company override is applied; given both, then the project's `replace` override wins whole and its `extend` override is applied on top of the company's result ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)), and the manifest records both paths and hashes.
5. Given a company configuration that would remove or weaken one of the person's controls, or a person-only action, when it is read, then it is refused: a company level may add checks, never remove one ([BR-F5-12](../../../02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
6. Given a newer signed tag in the company's repository whose `engine` range fits, when `hscaffold doctor` runs, then it says so; `hscaffold company update` (Proposed name) shows the change of every resolved key and rendered file and writes nothing until the person confirms; the change reaches the project through a pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)), and the rollback is the previous pin.
7. Given `hscaffold init` or `hscaffold adopt`, when the wizard runs, then it asks whether the company has a shared configuration and, given its URL, writes `extends` with the newest fitting version after the preview.
8. Given no `extends`, when any command runs, then the project behaves as today ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Locked company keys changed by a project without a refusal: 0. Company configurations read whose hash differs from the lock: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F1 Project setup](../../../02-functional/f01-project-setup/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md), [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md).

## 🧪 Tests

A local Git repository holds a signed company configuration: two sample projects extend it; a company pin and a company override reach both; a project key wins over an unlocked company key and is refused on a locked one; a company configuration that turns the plan approval off is refused; a newer tag reported by `doctor` and taken by `company update` after its preview; a project with no `extends` unchanged. On Windows, macOS and Linux.

## ❓ Open questions

[Q16](../../../07-questions/q16-domains-and-programmes-over-several-repositories.md), left open: a company level by source does not need it.

---

⬅️ [REQ-T01-12 Pack kinds for skills, hooks and MCP servers](req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T01-14 A personal level for the method, on one's own tickets](req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)
