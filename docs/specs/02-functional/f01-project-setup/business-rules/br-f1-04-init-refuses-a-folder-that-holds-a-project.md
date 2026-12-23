🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F1-04 `init` refuses a folder that holds a project

# 📏 BR-F1-04 `init` refuses a folder that holds a project

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

`hscaffold init` refuses a folder that holds a project, before any question, and names the folder and the reason. An empty folder, a folder that holds only a Git repository, and a folder with an interrupted setup are accepted.

## 💭 Why

`init` generates files, and a folder that already holds work would see them mixed with it or overwritten. An existing project goes through `hscaffold adopt` ([D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md)), which extracts its rules first and backs up what it changes ([BR-F2-01](../../../02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)). A finished setup is changed with `hscaffold upgrade` ([UC-F3-01](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md)). This is also what makes a run safe to repeat: running `init` again on a finished setup changes nothing.

## 🔎 Examples

| Folder holds | Result |
| --- | --- |
| Nothing | Accepted |
| Only `.git/` | Accepted (Proposed) |
| `.DS_Store` or `Thumbs.db` and nothing else | Accepted: operating system files are ignored (Proposed) |
| Only the file given to `--config` | Accepted |
| Only `INTERVIEW.md` and a `harness.yaml` written by the interview, no manifest | Accepted: the interview may come before `init` (Proposed) |
| `harness.yaml` and an unfinished setup state | Accepted: resumed ([UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)) |
| A manifest of a finished setup | Refused: "already set up, use `hscaffold upgrade`", exit code 1 |
| `pyproject.toml`, `package.json` or any source file | Refused: "holds a project, use `hscaffold adopt`", exit code 1 |
| A `README.md` alone | Refused: any file other than the ones above counts (Proposed, conservative) |

## 📍 Applies to

[UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-06](../../../02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md), [UC-F1-08](../../../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-09](../../../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md), [FL-F1-02](../../../02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md). It reads [E-F1-02](../../../02-functional/f01-project-setup/data/e-f1-02-setup-step.md) and [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md).

## 🚧 Exceptions

None: no option overrides it. A person who wants the harness on a populated folder uses `hscaffold adopt` ([F2](../../../02-functional/f02-project-adoption/README.md)).

## 🎛️ Configurable

No. The ignored operating system file names are fixed in the engine (Proposed).

## ❓ Open questions

None.

---

⬅️ [BR-F1-03 A replay asks no question](br-f1-03-a-replay-asks-no-question.md) · ⬆️ [Up](README.md) · ➡️ [BR-F1-05 Each step can run again and skips what is done](br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
