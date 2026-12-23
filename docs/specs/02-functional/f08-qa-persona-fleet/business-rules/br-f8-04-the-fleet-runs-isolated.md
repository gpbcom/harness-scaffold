🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F8-04 The fleet runs isolated

# 📏 BR-F8-04 The fleet runs isolated

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The fleet runs isolated: in an ephemeral non-root runner with only the specification export, an egress allowlist, a canary file and deny rules, and a run is identified by the hash of its inputs.

## 💭 Why

Isolation is what makes [BR-F8-01](../../../02-functional/f08-qa-persona-fleet/business-rules/br-f8-01-the-fleet-never-sees-the-code.md) real, and it limits the harm an agent can do on a network. A run identity makes the same event harmless to deliver twice.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The runner reaches one allowed host and a non-allowed host is refused | `qa doctor` passes |
| The runner holds a credential for the code repository or the image registry | Fails |
| The specification export is read-only and its checksum matches | Passes |
| A source-code file is in the export | Run refused as `aborted-isolation` |
| A canary string is found in an output | Isolation incident: run aborted, nothing filed |
| The same release, build, export, fleet version and seed arrive twice | One run |
| A new build of the same release | A new run key and a full run |
| The product has no test-environment contract | Run degraded, cannot pass |

## 📍 Applies to

- [📝 UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md) (the replay runs in the same runner).
- [🗃️ E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) (the run key and the degraded flag).

## 🚧 Exceptions

A replay may run outside the runner with `--local` (Proposed), with a warning, because it runs one stored script and starts no agent.

## 🎛️ Configurable

The egress allowlist (`qa.egress-allowlist`, Proposed), the runner image (`qa.runner.image`, Proposed) and the cap on new items are configurable. The isolation controls are not: a run cannot be started with fewer of them.

## ❓ Open questions

None.

---

⬅️ [BR-F8-03 Every bug cites the specification it contradicts](br-f8-03-every-bug-cites-the-specification-it-contradicts.md) · ⬆️ [Up](README.md) · ➡️ [BR-F8-05 Bugs are filed through the project-management adapter](br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)
