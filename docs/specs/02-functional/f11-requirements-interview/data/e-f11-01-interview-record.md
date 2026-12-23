🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F11-01 Interview record

# 🗃️ E-F11-01 Interview record

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

The interview record: the one file in which the interview's answers, decisions, proposals and open topics are kept, and the only input from which the specifications are generated ([BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md), [D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). It generalises the founding interview of Harness-Scaffold, `docs/INTERVIEW.md`, which has a section per subject, a decision table in each, and a "Next step" and a "Done on" line.

## 🏷️ Fields

The file has one header, one section per topic and a closing group of sections. Its fields:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| Title | heading | yes | `# Interview record: <project name>` | `# Interview record: acme-api` |
| `status` | `draft`, `in-review`, `confirmed` | yes | Moves as [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) says | `draft` |
| `catalogue-version` | string | yes | The version of the catalogue that asked ([E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md)) | `1` |
| `started` | date | yes | ISO 8601 date | `2026-12-03` |
| `ai-tool` | string | yes | The tool that ran it, a `harness.yaml` `ai-tools` id | `claude-code` |
| `confirmed-by`, `confirmed-on` | string, date | when `confirmed` | The person and the date of [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) | `Ana`, `2026-12-10` |
| Topic section | `## <ID> <title>` | one per topic | Holds the topic's answers ([E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)) | `## TT-02 Git host` |
| Answer rows | table | per topic | Question, answer, state, who, date, `harness.yaml` key | see below |
| `## Decisions` | table | yes | One line per `answered` topic: topic and decision, sorted by topic ID | |
| `## Proposals to confirm` | list | yes | Every `proposed` answer with its source; "None" when empty | |
| `## Open topics` | table | yes | Every `open` topic with its reason | |
| `## Not applicable` | table | yes | Every `not-applicable` topic with its reason | |
| `## Next step` | text | yes | The generation of [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md) and `hscaffold init` ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)) | |
| `Done on` | line | when `confirmed` | `Done on <date>:` and what was generated | |
| `## Machine-readable record` | fenced YAML block `interview-record` | yes | See below. This block is what the generation reads (Proposed) | |

A topic section in the record (a Proposed shape):

```markdown
## TT-02 Git host

| Question | Answer | State | Given by | On | Key |
| --- | --- | --- | --- | --- | --- |
| TT-02.1 Which Git host? | GitLab | answered | Ana | 2026-12-03 | `git.host` |
| TT-02.2 Branch names? | main, develop (Proposed) | proposed | scan: `.git/HEAD` | 2026-12-03 | `git.main-branch` |
```

The machine-readable block, with the same facts as the sections (Proposed: a fenced YAML block, not front matter, so that the file stays one readable page; the choice is the owner's to confirm):

```yaml
interview-record:
  status: draft
  catalogue-version: 1
  topics:
    - id: TT-02
      state: answered
      answers:
        - id: TT-02.1
          answer: gitlab
          option: gitlab
          state: answered
          given-by: Ana
          on: 2026-12-03
          harness-key: git.host
```

## 🧬 Relations

- Has many [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md) topics, each with its [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md) answers.
- Built from the [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) question catalogue, and checked against [E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md) for coverage.
- Writes the keys of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) (`harness.yaml`).
- Read by the generation of [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), which makes [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md) pages from it.

## ♻️ Lifecycle

- **draft:** created at [UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), filled by [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md) and [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md).
- **in-review:** while [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md) runs, and after any change to a confirmed record ([UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)).
- **confirmed:** when the person confirms it. Only this state is generated from ([BR-F11-06](../../../02-functional/f11-requirements-interview/business-rules/br-f11-06-the-interview-record-is-the-only-input-of-the-generated-specifications.md)).
- A record is never deleted by the tool. A new interview moves the old file to a backup beside it (Proposed).

## 📍 Where it is stored

At `specs.interview.record` of `harness.yaml` (Proposed key, default `docs/INTERVIEW.md`), in the project, versioned with the code. It is a project file in every scope: a global scope never holds an interview ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)). It is not a managed file, so an upgrade never rewrites it.

## 🛂 Format and validation

- Markdown, UTF-8, `\n` line endings on write ([REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md)), with the answers in the tables and the machine-readable block as a fenced `yaml` block named `interview-record`.
- The sections and the block hold the same facts. When they differ, the tool names the topic and asks which stands, and never repairs the file on its own (Proposed).
- A parse error names the line and the reason. A state outside the list, a topic ID absent from the catalogue (other than `retired`), an answer with no author or no date, and an `answered` answer with no text are refused.
- A text that looks like a secret is refused ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)).
- Written atomically (Proposed), so a stop leaves the old or the new file.

## 🔗 Used by

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md), [UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md), [UC-F11-04](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md), [UC-F11-05](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md), [UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md), [UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md), [UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md), [FL-F11-01](../../../02-functional/f11-requirements-interview/flows/fl-f11-01-from-the-interview-to-the-specifications.md).

## ❓ Open questions

None: the file's name and purpose are decided ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). The format of its machine-readable part is "(Proposed)" and waits for the owner.

---

⬆️ [Up](README.md) · ➡️ [E-F11-02 Question catalogue](e-f11-02-question-catalogue.md)
