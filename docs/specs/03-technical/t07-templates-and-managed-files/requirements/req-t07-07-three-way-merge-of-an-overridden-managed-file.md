🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📄 [T7 Templates and managed files](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T07-07 Three-way merge of an overridden managed file

# 📌 REQ-T07-07 Three-way merge of an overridden managed file

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

The engine must merge, at upgrade, an overridden managed file in three ways, from the engine's previous render, the engine's new render and the team's override, so that a team's change and the engine's change both survive when they do not overlap, and must ask about an overlap.

## 💭 Why

[BR-F3-10](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): an override that replaces a file loses the engine's later improvements to it, and a team that edits the new render by hand loses its own. [BR-F3-02](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-02-an-override-is-never-overwritten.md) still holds: an override is never overwritten silently, so an overlap is asked about.

## ☑️ Acceptance criteria

1. Given an override that opts in to the merge (`merge: three-way`, Proposed), when `hscaffold upgrade` runs, then the file is rendered from the previous template, the new template and the override, and the result holds both changes where they do not overlap.
2. Given a change of the engine and a change of the team on the same lines, when the merge runs, then it is not resolved: the overlap is shown with both sides and the recommended one first as a clarification question, and the file is left as it was until the person answers ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
3. Given the preview, when it is shown, then it lists each merged file with its merged and its overlapping hunks ([S-F3-01](../../../02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md), [REQ-T07-06](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-06-preview-of-every-change.md)).
4. Given `--yes` and an overlap, when the command runs, then the file is skipped, named, and the exit code is `1`, as for a drifted file.
5. Given the override file, when the merge is done, then the override file is byte-identical ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
6. Given an override that does not opt in, when `upgrade` runs, then it behaves as today and its existing tests pass unchanged ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Overrides changed by a merge: 0. Overlaps resolved without the person's answer: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

`tests/engine/managed/merge/` merges a sample template with a team's override, with and without an overlap, in preview, `--yes` and interactive modes, on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.29).

## ❓ Open questions

None.

---

⬅️ [REQ-T07-06 Preview of every change](req-t07-06-preview-of-every-change.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T07-08 Changes a project needs come as one previewed change set](req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)
