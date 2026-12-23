🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-05 Each step can run again and skips what is done

# 📏 BR-F1-05 Each step can run again and skips what is done

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Each setup step can run again, and a step recorded `done` is skipped. A step is recorded `done` only after all its files are written, so an interrupted setup resumes at the first step not done and ends with the same files as an uninterrupted one.

## 💭 Why

Every harness command can run again on the same input and does nothing twice ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)). A kill, a power cut or a full disk must not leave a half-written file that a resume repeats or corrupts (roadmap phase P2, risks). SimpleERP's harness works the same way: a re-run skips every task already integrated.

## 🔎 Examples

| Case | Result |
| --- | --- |
| The run is killed during the third step, then run again | Passes: steps one and two skipped, step three redone from its start |
| The run is killed after step three wrote its files but before it was recorded | Passes: step three runs again and rewrites the same bytes |
| `init` runs on a finished setup | Passes: refused, nothing changes ([BR-F1-04](../../../02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)) |
| A step records `done` first, then writes its files | Fails: the record comes last |
| A step writes a file in place and is killed halfway | Fails: files are written to a temporary name and renamed |
| A done step's file was deleted by hand | Passes: not redone, reported by `hscaffold doctor` ([UC-F3-05](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)) |

## 📍 Applies to

[UC-F1-07](../../../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md). It governs [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md).

## 🚧 Exceptions

A step that failed, or that was `running` at the stop, is not done and runs again.

## 🎛️ Configurable

No.

## ❓ Open questions

None.

---

⬅️ [BR-F1-04 `init` refuses a folder that holds a project](br-f1-04-init-refuses-a-folder-that-holds-a-project.md) · ⬆️ [Up](README.md) · ➡️ [BR-F1-06 No credential is ever written to `harness.yaml`](br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
