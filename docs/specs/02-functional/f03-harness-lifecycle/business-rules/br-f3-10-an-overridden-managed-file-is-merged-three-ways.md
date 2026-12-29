🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › ♻️ [F3 Harness lifecycle](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F3-10 An overridden managed file is merged three ways

# 📏 BR-F3-10 An overridden managed file is merged three ways

**Status:** ✅ specified

## <a id="statement"></a>🗣️ Statement

When an upgrade finds a managed file that the team overrode and the engine's template also changed, the preview offers a three-way merge of the template the override was made against, the team's file and the new template. A change of the team and a change of the engine that do not overlap both survive. An overlap is asked about, never resolved silently. Until the person confirms the merge, the managed file stays as it is today, and the override file is never rewritten.

## 💭 Why

The owner's request of 2026-12-11 (the benchmark of BMAD and OpenSpec, 2026-12-03, rates both as keeping customisations through upgrades). Today an override wins whole, so an engine fix to the same file never reaches the team ([BR-F3-02](br-f3-02-an-override-is-never-overwritten.md)). The merge brings both, and keeps today's behaviour by default ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| The team changed line 3, the engine changed line 20 | The preview offers the merged file with both changes |
| Both changed line 3 | The preview shows the two texts and asks, with "keep the team's text" first (the recommended one, as the override wins today) |
| The person declines the merge | The managed file is the override, as today, and the report lists the engine's changes that were not merged |
| No terminal and no `--yes` | The preview is printed, nothing is written, exit `1` ([BR-F3-08](br-f3-08-nothing-is-written-without-the-person-s-approval.md)) |
| `--yes` | Non-overlapping changes are merged. An overlap keeps the team's text and is listed, and the exit code is `1` as for a drifted file |
| The override file | Never rewritten, whatever the answer ([BR-F3-02](br-f3-02-an-override-is-never-overwritten.md)) |

## 📍 Applies to

[UC-F3-01](../use-cases/uc-f3-01-upgrade-the-engine-and-the-managed-files.md), [UC-F3-02](../use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md), [E-F3-01](../data/e-f3-01-manifest-of-managed-files.md), [E-F3-02](../data/e-f3-02-override.md), [S-F3-01](../screens/s-f3-01-upgrade-preview.md), [REQ-T07-07](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md).

## 🚧 Exceptions

None. A file with no override is rewritten from its template as before.

## 🎛️ Configurable

No. The merge is offered in the preview, and the person may decline it for each file.

## ❓ Open questions

None.

---

⬅️ [BR-F3-09 The engine never manages its own repository unless told to](br-f3-09-the-engine-never-manages-its-own-repository-unless-told-to.md) · ⬆️ [Up](README.md) · ➡️ [BR-F3-11 No level weakens a control, and a locked key stays locked](br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)
