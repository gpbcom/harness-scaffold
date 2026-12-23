🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-06 Review and confirm the proposed rules

# 📝 UC-F2-06 Review and confirm the proposed rules

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

The maintainer reviews every proposed rule, grouped by source, and confirms, edits or rejects each one before anything is installed.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

Only the rules the team agrees with enter the harness, each with its source and enforcer visible, and the unenforced ones clearly marked.

## ⚡ Trigger

The step after the extractions ([UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) to [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md)), in the same `hscaffold adopt` run, or `hscaffold adopt --review` to reopen a saved review (Proposed flag).

## ⏰ Frequency

Once per adoption, and again when new rules are proposed by a later run.

## 🛫 Preconditions

- At least one rule was extracted or inferred. With none, the step shows that and goes to [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).
- A terminal with a TTY, or a saved review file for a non-interactive run (see Alternative flows 1).

## 🛬 Postconditions

- On success: every rule has a decision (`confirmed`, `edited` or `rejected`) saved in the review file `.hscaffold/adoption/review.yaml` (Proposed), so an interrupted review resumes. Rules the maintainer leaves undecided stay `proposed` and are not installed.
- On failure: nothing is installed; the decisions already made are kept.

## 👣 Main flow

1. The engine merges rules found by several sources into one rule with all its sources ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)) and marks each rule unenforced or enforced ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
2. `hscaffold` shows [S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md): rules grouped by source, each with its statement, citation, enforcers and its status, with "(Proposed)" on inferred ones.
3. The maintainer opens a rule to see its sources, its excerpt and its enforcers.
4. The maintainer chooses: confirm, edit the statement, or reject. A bulk action confirms or rejects a whole group.
5. When a rule is edited, the engine keeps the original statement and the source, and records the edited text as the rule's statement.
6. The engine saves the decision to the review file after each choice.
7. When every rule has a decision, `hscaffold` shows the summary: counts per status, unenforced rules, and what is not read, and asks for confirmation to continue.
8. On confirmation, the engine continues with [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).

## 🛤️ Alternative flows

1. **Non-interactive mode (step 2).** With no TTY, or `--non-interactive` (Proposed, [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)), nothing is asked. The engine reads the decisions from the review file; a rule with no decision stays `proposed` and is kept out of the installation. The run exits with a message naming how many rules wait for review ([BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).
2. **Merge by hand (step 4).** The maintainer marks two listed rules as the same rule; they become one with all sources.
3. **Split (step 4).** The maintainer splits a rule that holds two instructions into two (Proposed).
4. **Resume (step 2).** A review file exists. The tool shows the saved decisions and asks only about the rest.
5. **Leave for later (step 4).** The maintainer skips a rule; it stays `proposed` and is asked about again at the next run.
6. **Conflict (step 3).** Two rules with different values (line length 100 and 120) are flagged; the maintainer must pick one or reject both before continuing.

## 🚨 Error flows

1. **Edited statement empty or too long (step 5).** The tool refuses it and says what is allowed.
2. **Review file unreadable or invalid (step 4 or alternative 1).** The tool names the field and line, and does not overwrite the file.
3. **Terminal closed or interrupted (step 6).** Decisions already saved remain; the next run resumes.
4. **Confirmation refused (step 7).** Nothing is installed, the review is kept, and the run exits with a code that says it was cancelled.

## 📏 Business rules

[BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md).

## 🗃️ Entities

Changes the `status` and `statement` of [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), and reads [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md).

## 🎛️ Commands and configuration

`hscaffold adopt`, `hscaffold adopt --review` (Proposed), `--non-interactive` ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)). File: `.hscaffold/adoption/review.yaml` (Proposed).

## 📁 Files written

`.hscaffold/adoption/review.yaml` (Proposed): the decisions, one entry per rule. It holds no secret and is not a managed file until [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) lists it.

## 🪛 Adapters involved

None: the review is done by the engine and the terminal kit ([REQ-T09-01](../../../03-technical/t09-terminal-experience/requirements/req-t09-01-rich-prompts-summaries-and-progress-bars.md)).

## 🤖 AI involvement

None. An agent never confirms or rejects a rule, and never edits one.

## 🖥️ Terminal screens

[S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) Rule review, then the summary of [S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md) before installation.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Merge same rules, mark unenforced"] --> B{"Any rule?"}
    B -- "No" --> Z["Go to UC-F2-07"]
    B -- "Yes" --> C{"TTY?"}
    C -- "No" --> ALT1["Alternative: read decisions from the review file"]
    ALT1 --> ALT1B["Rules with no decision stay Proposed, kept out"]
    ALT1B --> S
    C -- "Yes" --> D{"Review file exists?"}
    D -- "Yes" --> ALT4["Alternative: resume, ask only the rest"]
    D -- "No" --> E["Show S-F2-02"]
    ALT4 --> E
    E --> F{"Maintainer choice"}
    F -- "Confirm" --> G["Status confirmed"]
    F -- "Edit" --> H{"Statement valid?"}
    H -- "No" --> E1["Error: refuse, say what is allowed"]
    E1 --> F
    H -- "Yes" --> I["Status edited"]
    F -- "Reject" --> J["Status rejected"]
    F -- "Skip" --> ALT5["Alternative: stays Proposed"]
    F -- "Merge or split" --> ALT2["Alternative: change the rule list"]
    ALT2 --> F
    G --> K["Save the review file"]
    I --> K
    J --> K
    ALT5 --> K
    K --> L{"Conflict between rules?"}
    L -- "Yes" --> ALT6["Alternative: pick one or reject both"]
    ALT6 --> F
    L -- "No" --> M{"All decided?"}
    M -- "No" --> F
    M -- "Yes" --> S["Show the summary"]
    S --> T{"Maintainer confirms?"}
    T -- "No" --> E4["Error: cancelled, review kept, exit non-zero"]
    T -- "Yes" --> Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant F as Review file
    H->>E: merge(rules), mark unenforced
    E-->>H: rules by source
    H-->>M: S-F2-02
    loop each rule
        M->>H: confirm, edit or reject
        H->>E: decide(rule, decision)
        E->>F: save decision
    end
    H-->>M: summary of counts
    M->>H: confirm
    H->>E: continue to installation
```

## ☑️ Acceptance criteria

1. Given a rule found by two sources, when the review opens, then it is shown once with both sources.
2. Given a rejected rule, when the installation ends, then the rule is in no installed file.
3. Given no TTY and a review file that confirms two rules and leaves one undecided, when the run ends, then only the two are installed and the output names the one waiting.
4. Given an interrupted review, when `hscaffold adopt` runs again, then only the undecided rules are asked about.
5. Given an edited rule, when the report is written, then it shows the edited statement and the original text.
6. Given an unenforced rule, when it is shown, then it carries the word "unenforced", not only a colour.

## 🎚️ Non-functional notes

- Review of 200 rules stays usable: groups collapse, bulk actions exist, and the screen paginates (Proposed).
- Keyboard only, on every terminal of Windows, macOS and Linux ([REQ-T09-04](../../../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)).
- The review file is plain YAML with `\n` line endings, readable in a pull request.

## 📝 Related use cases

Before: [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md). Next: [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md). Rules written afterwards: [UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-05 Infer the code conventions with an agent](uc-f2-05-infer-the-code-conventions-with-an-agent.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-07 Install the harness on the adopted project](uc-f2-07-install-the-harness-on-the-adopted-project.md)
