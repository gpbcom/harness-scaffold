🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-05 Infer the code conventions with an agent

# 📝 UC-F2-05 Infer the code conventions with an agent

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A read-only agent reads the project's code and proposes the conventions it follows without a written rule, each marked "(Proposed)" with the files that show it.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The unwritten habits of the codebase (naming, folder layout, error handling, test shape) are seen and offered to the team as rules to confirm, never imposed.

## ⚡ Trigger

The step after [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) in the same `hscaffold adopt` run, unless inference is switched off.

## ⏰ Frequency

Once per adoption. A maintainer may run it again on one area of the code.

## 🛫 Preconditions

- At least one AI coding tool adapter is available and supports headless runs ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md), [D13](../../../06-decisions/technical/d13-engine-orchestrator.md)).
- The inference is not switched off with `rules.adoption.inference.enabled: false` (Proposed key).
- The maintainer accepts that code is sent to the AI coding tool the agent runs through, shown on [S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) before the run starts (Proposed).

## 🛬 Postconditions

- On success: [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) rules with the status `proposed`, each with at least one file as evidence and the label "(Proposed)" ([BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)). The folder is unchanged ([BR-F2-06](../../../02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)).
- On failure or refusal: no inferred rule; the three deterministic sources are still kept.

## 👣 Main flow

1. The engine builds the agent's brief: the languages found, the rules already extracted (so the agent does not repeat them), and the task "describe conventions the code follows that no rule states, with the files that show each one".
2. The orchestrator starts one agent through the AI coding tool adapter, with only read tools: read, search and list files ([REQ-T06-02](../../../03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md), [I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).
3. The orchestrator limits the run in time and, if the project sets one, in cost ([Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)).
4. The agent returns its conventions as structured data: a statement, a short reason, and the files and lines that show it.
5. The engine checks the answer: each convention has a statement and at least one file that exists in the project, at a line that exists. A convention with no file, or a file that does not exist, is dropped and logged.
6. The engine checks that the folder is unchanged (hash) and creates one rule per convention, status `proposed`, source kind "inferred" with the evidence files ([BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).
7. The engine drops a convention that restates an extracted rule and adds its evidence to that rule as a source instead ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
8. The engine continues with [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## 🛤️ Alternative flows

1. **Inference switched off (precondition).** The step is skipped and the report says "inference not run, by configuration".
2. **No AI coding tool available (precondition).** The step is skipped with the reason and the way to enable one; adoption goes on with the three other sources.
3. **A large repository (step 1).** The brief names the folders to read one area at a time (Proposed: one agent run per top-level folder, run in parallel within the orchestrator's limits, [REQ-T06-08](../../../03-technical/t06-orchestrator/requirements/req-t06-08-limits-on-agents-cpu-and-memory.md)).
4. **Non-interactive mode (step 1).** The step runs when `rules.adoption.inference.enabled` is true; its rules stay `proposed` and are not installed unless the review file confirms them ([UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)).

## 🚨 Error flows

1. **The agent tries to write (step 2).** The run has no write tool, so the attempt fails the run; the engine discards its output and the folder is checked unchanged ([BR-F2-06](../../../02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md)).
2. **Folder changed (step 6).** The hash differs from before. The engine stops, discards the inferred rules, reports the changed files and exits non-zero. It does not revert them.
3. **Run times out or the limit is reached (step 3).** The partial answer is kept only if every convention in it passes step 5, and the report notes the incomplete run.
4. **The answer is not valid (step 4).** It is not structured data. The engine retries once, then skips the step with the reason.
5. **Tool not signed in or missing credential (step 2).** The run does not start; the message names the tool and the way to sign in ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 📏 Business rules

[BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md), [BR-F2-06](../../../02-functional/f02-project-adoption/business-rules/br-f2-06-the-inference-agent-only-reads-the-code.md), [BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).

## 🗃️ Entities

Creates [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) (kind "inferred") in memory.

## 🎛️ Commands and configuration

`hscaffold adopt`. Keys (Proposed): `rules.adoption.inference.enabled` (default `true`), `rules.adoption.inference.ai-tool` (default: the first of `ai-tools` that supports headless runs), and the limits of [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

## 📁 Files written

None. The agent run is logged in the orchestrator's journal, kept outside the project's tracked files (Proposed).

## 🪛 Adapters involved

The AI coding tool adapter chosen for the run ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), through the orchestrator ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)).

## 🤖 AI involvement

The agent may read and search files and answer with conventions. It must never write, delete or move a file, run a command that changes anything, open a pull request, call a service outside the AI tool, or change its own tools. It must never present a convention as confirmed ([BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).

## 🖥️ Terminal screens

[S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) (the notice before the run), [S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) (the proposed rules, marked "(Proposed)").

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Build the brief"] --> B{"Inference enabled?"}
    B -- "No" --> ALT1["Alternative: skip, report not run by configuration"]
    B -- "Yes" --> C{"AI tool available and signed in?"}
    C -- "No" --> ALT2["Alternative: skip, name how to enable one"]
    C -- "Yes" --> D["Start a read-only agent"]
    D --> E{"Agent tries to write?"}
    E -- "Yes" --> E1["Error: run fails, output discarded"]
    E -- "No" --> F{"Within time and cost limits?"}
    F -- "No" --> E3["Error: keep only valid partial answer, note incomplete"]
    F -- "Yes" --> G{"Answer valid?"}
    G -- "No" --> E4["Error: retry once, then skip with the reason"]
    G -- "Yes" --> H["Check each convention has an existing file and line"]
    E3 --> H
    H --> I{"Folder hash unchanged?"}
    I -- "No" --> E2["Error: stop, discard, list changed files"]
    I -- "Yes" --> J["Create rules, status Proposed"]
    J --> K{"Restates an extracted rule?"}
    K -- "Yes" --> L["Add evidence as a source of that rule"]
    K -- "No" --> M["Keep as a new proposed rule"]
    L --> N["Go to UC-F2-06"]
    M --> N
    ALT1 --> N
    ALT2 --> N
    E1 --> N
    E4 --> N
    E2 --> Z["Exit non-zero"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant O as Orchestrator
    participant A as AI tool adapter
    participant G as Agent
    M->>H: hscaffold adopt
    H->>E: infer(project, extracted rules)
    E->>O: run(brief, read-only tools, limits)
    O->>A: start headless agent
    A->>G: brief
    G-->>A: conventions with files and lines
    A-->>O: answer
    O-->>E: answer
    E->>E: validate files, check folder hash
    E-->>H: proposed rules
    H-->>M: S-F2-02
```

## ☑️ Acceptance criteria

1. Given a sample whose code follows a naming habit no rule states, when the step runs, then a rule marked "(Proposed)" exists with at least one existing file as evidence.
2. Given an agent forced to write a file, when the step runs, then the run fails, the folder hash is unchanged and no inferred rule is created.
3. Given an answer that names a file which does not exist, when the step runs, then that convention is dropped and logged.
4. Given inference switched off, when `hscaffold adopt` runs, then no agent starts and the report says so.
5. Given a convention that restates an extracted rule, when the step runs, then one rule exists with both sources.
6. Given no TTY, when the step runs, then inferred rules are created as `proposed` and none is installed without confirmation.

## 🎚️ Non-functional notes

- Source code is sent to the AI coding tool the maintainer chose. The notice on [S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) says so and names the tool.
- The cost and time limits wait for [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md); until then the AI tool's own limits apply.
- No secret from the project is put in the brief: files that match known secret files (`.env`, key files) are excluded from the agent's reading (Proposed, [REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📝 Related use cases

Before: [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md). Next: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md). Specifying the code, not its conventions: [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of agent runs).

---

⬅️ [UC-F2-04 Extract what CI, hooks, CODEOWNERS and branch protection enforce](uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-06 Review and confirm the proposed rules](uc-f2-06-review-and-confirm-the-proposed-rules.md)
