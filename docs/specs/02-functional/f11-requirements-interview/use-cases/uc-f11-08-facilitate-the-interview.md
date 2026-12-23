🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F11-08 Facilitate the interview

# 📝 UC-F11-08 Facilitate the interview

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When the person asks for it, the interview is facilitated by a panel of role agents who read the record with fresh eyes, and by techniques of elicitation: advanced elicitation, brainstorming, a PRFAQ, and probes of edge cases and prohibitions. Everything they offer is a proposal until the person chooses it. The interview is unchanged when the person does not ask.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

Fewer gaps in the record: the questions nobody asked, the edge cases nobody thought of and the things the product must never do are found before the specifications are generated.

## ⚡ Trigger

`hscaffold interview --facilitate` (Proposed option), or the choice "Facilitate this topic" offered at the end of a topic. `interview.facilitation` (Proposed) sets it on for a project, and its default is off.

## ⏰ Frequency

Once for a topic, on the topics the person chooses, in one sitting or several.

## 🛫 Preconditions

- The interview is started and `INTERVIEW.md` exists ([UC-F11-01](uc-f11-01-start-the-requirements-interview.md)).
- An AI coding tool is set up, since the panel is made of agents.

## 🛬 Postconditions

- **Succeeded:** the record holds the proposals the person kept, each in state `proposed` then `answered` by the person's choice ([E-F11-04](../data/e-f11-04-answer.md)), and the objectives in three bands ([BR-F11-08](../business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)).
- **Failed or stopped:** the answers given stay, the unchosen proposals stay `proposed` or are dropped, and the interview can resume ([UC-F11-04](uc-f11-04-pause-and-resume-an-interview.md)).

## 👣 Main flow

1. The person asks for facilitation on a topic, for example FT-03 Objectives.
2. The panel reads the record so far: an analyst, a product manager, a UX designer, an architect and a product owner, each as an agent with its own view, each reading with fresh eyes and none seeing the others' notes.
3. Each agent returns what it finds missing, contradictory or risky in the record, as proposals.
4. The tool merges the proposals, removes the duplicates and shows them one at a time, with their options and the recommended one first ([BR-F11-04](../business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
5. The person keeps, changes or rejects each. A kept proposal becomes an answer, given by the person ([BR-F11-03](../business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
6. On request, the tool runs a technique on the topic: advanced elicitation (deeper questions on an answer), brainstorming (ideas to choose from), a PRFAQ (the press release and the questions asked of it), or probes of edge cases and prohibitions ("what must the product never do?").
7. For each objective, the tool asks for its three bands ([BR-F11-08](../business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)).
8. The tool goes on with the interview ([UC-F11-02](uc-f11-02-define-the-functional-requirements.md)).

## 🛤️ Alternative flows

1. At step 1, the person does not ask: the interview runs as it does today, with no agent beyond the one that asks the questions.
2. At step 2, the person picks the roles: only the chosen agents read.
3. At step 6, the person stops a technique: what was kept stays, and the rest is dropped.

## 🚨 Error flows

1. The AI tool call fails (step 2): the error is printed, the interview goes on without the panel, and nothing is written.
2. No AI coding tool is set up (precondition): the choice is not offered, and the interview runs as today.
3. An agent proposes an answer for the person (any step): it stays `proposed`. It is never recorded as `answered`.

## 📏 Business rules

- [📏 BR-F11-03](../business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)
- [📏 BR-F11-04](../business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)
- [📏 BR-F11-08](../business-rules/br-f11-08-objectives-are-stated-in-three-bands.md)

## 🗃️ Entities

- [🗃️ E-F11-01](../data/e-f11-01-interview-record.md) (changed)
- [🗃️ E-F11-04](../data/e-f11-04-answer.md) (created)

## 🎛️ Commands and configuration

- `hscaffold interview --facilitate` (Proposed).
- `harness.yaml`: `interview.facilitation` (default off) and `interview.panel` (the roles, Proposed).

## 📁 Files written

- `INTERVIEW.md`: the kept answers, and the proposals not yet chosen.

## 🪛 Adapters involved

- The AI coding tool adapter, for the panel agents ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)).

## 🤖 AI involvement

- The panel proposes and never answers. Each proposal says which role made it and why.
- No agent writes an answer as the person's, or marks a topic `answered` ([BR-F11-03](../business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).

## 🖥️ Terminal screens

- [🖥️ S-F11-01](../screens/s-f11-01-interview-question.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Person asks to facilitate a topic"] --> B{"Facilitation on, and an AI tool set up?"}
    B -->|"no"| C["Interview as today"]
    B -->|"yes"| D["Panel agents read the record, each alone"]
    D -->|"AI tool call fails"| E1["Error: go on without the panel"]
    D --> F["Merge the proposals, remove duplicates"]
    F --> G["Show each proposal, recommended option first"]
    G --> H{"Person keeps it?"}
    H -->|"yes or changed"| I["Record it as the person's answer"]
    H -->|"no"| J["Drop it"]
    I --> K["Technique on request: elicitation, brainstorm, PRFAQ, probes"]
    J --> K
    K --> L["Ask the three bands of each objective"]
    L --> C
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant T as AI coding tool
    participant H as hscaffold
    participant R as INTERVIEW.md
    P->>H: interview --facilitate
    H->>T: panel roles read the record
    T-->>H: proposals by role
    H-->>P: one proposal at a time, recommended first
    P->>H: keep, change or reject
    H->>R: write the answers the person chose
    H-->>P: next question
```

## ☑️ Acceptance criteria

1. Given a project that does not ask for facilitation, when the interview runs, then it is the interview of today and no panel agent starts.
2. Given facilitation on, when the panel reads, then each role returns its proposals without seeing another's.
3. Given a proposal the person does not choose, when the interview ends, then it is not in the record as an answer.
4. Given a proposal the person keeps, when it is written, then its answer names the person.
5. Given the panel call fails, when the interview goes on, then no file is changed by the failure.

## 🎚️ Non-functional notes

- The panel costs agent calls only when asked for.
- The proposals are shown one at a time, never as a wall of text.

## 📝 Related use cases

- [📝 UC-F11-02](uc-f11-02-define-the-functional-requirements.md), [UC-F11-03](uc-f11-03-define-the-technical-requirements.md), [UC-F11-09](uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)

## ❓ Open questions

None.

---

⬅️ [UC-F11-07 Interview the team of an existing project](uc-f11-07-interview-the-team-of-an-existing-project.md) · ⬆️ [Up](README.md) · ➡️ [UC-F11-09 Draft the data model from the personas and entities](uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
