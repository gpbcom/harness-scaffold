🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-06 The CI pipeline of each host

# 📌 REQ-T03-06 The CI pipeline of each host

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must generate the CI pipeline of each host from templates that live beside its adapter, as managed files, so that each host runs the language packs' checks, the automerge and the release as the project's configuration says.

## 💭 Why

The checks of a project run in its CI ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) and the host's own pipeline is the enforcer of the merge rule ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)). SimpleERP's `.github/workflows/` is the model. A generated file is managed and checked for drift like any other ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)). When a pull request is merged, the others fall behind, and a pipeline that rebases them saves the person a step ([REQ-T03-08](../../../03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) adds the safeguards of projects with images, an API or front ends).

## ☑️ Acceptance criteria

1. Given `git.host: github`, when `init` or `upgrade` runs, then GitHub Actions workflow files are generated: the checks, the automerge where needed and the release.
2. Given `git.host: gitlab`, then a `.gitlab-ci.yml` is generated; given `bitbucket`, a `bitbucket-pipelines.yml`; given `plain`, none.
3. Given the languages of `harness.yaml`, when a pipeline is rendered, then it runs the `ci_steps` of each pack ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)) and only for what changed (Proposed).
4. Given a rendered pipeline, when it is checked, then it passes its host's own syntax check or schema.
5. Given a rendered pipeline, when the manifest is read, then the file is listed with its hash, and a hand edit is flagged by `hscaffold doctor --drift-only` ([REQ-T07-04](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)).
6. Given a team that needs a different step, when it adds an override, then the override is merged in and `upgrade` keeps it ([UC-F3-02](../../../02-functional/f03-harness-lifecycle/use-cases/uc-f3-02-customise-a-managed-file-through-an-override.md)).
7. Given a pipeline, when it is generated, then it holds no secret: tokens are named as the host's own secrets (Proposed).
8. Given `git.rebase-after-merge` set to true (Proposed key, false by default), when a pull request is merged into the main development branch, then the generated pipeline rebases every open pull request onto that branch, in one run per merge and not one per pull request, so that the CI minutes stay low ([D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)); on GitHub and GitLab, and a host that cannot do it reports the lack (Proposed).
9. Given the key false or absent, when a pipeline is rendered, then it is the one rendered today and no such workflow exists ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Hosts whose rendered pipeline passes its syntax check or schema: 3 of 3 (plain Git has none). Hand-edited pipeline files that `doctor` misses: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md) (the generation), [F3](../../../02-functional/f03-harness-lifecycle/README.md) (upgrade and drift), [F6](../../../02-functional/f06-board-gitflow-and-release/README.md) (automerge and release), [F7](../../../02-functional/f07-rules-and-enforcement/README.md) (the enforcers), [T7](../../../03-technical/t07-templates-and-managed-files/README.md).

## 🧪 Tests

`tests/extension/adapter/git/` renders each pipeline and validates it with the host's schema or linter, then edits it and runs the drift check ([P4](../../../00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md), ticket T4.07, and for the rebase [P6](../../../00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md), ticket T6.16). Run on the three systems.

## ❓ Open questions

None.

---

⬅️ [REQ-T03-05 Plain Git, with the hosting features off](req-t03-05-plain-git-with-the-hosting-features-off.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-07 The person behind each account](req-t03-07-the-person-behind-each-account.md)
