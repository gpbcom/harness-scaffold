# The head-to-head against BMAD and OpenSpec: the result

## Run

Mode: stand-in, the full run pending.

Stand-in agents: no contender's score holds until the full run.

## Versions

| Contender | Version |
| --- | --- |
| bmad | not measured |
| openspec | not measured |
| harness-scaffold | not measured |

## Matrix

| Criterion | Title | bmad | openspec | harness-scaffold | Winner |
| --- | --- | --- | --- | --- | --- |
| approval-gates | Approval gates | not measured | not measured | not measured | none |
| one-commit-per-ticket | One commit per ticket | not measured | not measured | not measured | none |
| file-ownership | File ownership | not measured | not measured | not measured | none |
| start-rule | Start rule | not measured | not measured | not measured | none |
| drift-checked-files | Managed and drift-checked files | not measured | not measured | not measured | none |
| spec-ids | Specifications with IDs | not measured | not measured | not measured | none |
| ai-tool-reach | Reach of AI coding tools | not measured | not measured | not measured | none |
| tracker-reach | Reach of trackers | not measured | not measured | not measured | none |
| elicitation | Elicitation | not measured | not measured | not measured | none |
| change-format | Change format | not measured | not measured | not measured | none |
| wording-checks | Checks of wording | not measured | not measured | not measured | none |
| contradictions | Contradictions across the specifications | not measured | not measured | not measured | none |
| terminology-drift | Terminology drift | not measured | not measured | not measured | none |
| corpus-meaning | Meaning across the whole corpus | not measured | not measured | not measured | none |
| tokens | Tokens used | not measured | not measured | not measured | none |
| time-s | Elapsed time | not measured | not measured | not measured | none |
| person-minutes | Minutes of the person | not measured | not measured | not measured | none |
| defects-after-merge | Defects found after the merge | not measured | not measured | not measured | none |
| ambiguities-found | Ambiguities found | not measured | not measured | not measured | none |

## Gaps

| Criterion | Reason | Next step |
| --- | --- | --- |
| approval-gates | not-measured | Add a probe that proves the gate on the existing sample, or close the gap in the engine |
| one-commit-per-ticket | not-measured | Add a probe that counts the commits of a merged ticket, or make the finish step write only one |
| file-ownership | not-measured | Add a probe where two tasks claim one file, or make the plan check refuse it |
| start-rule | not-measured | Add a probe that starts a ticket before its prerequisites, or make the start gate refuse it |
| drift-checked-files | not-measured | Add a probe that edits a managed file, or make the drift check report it |
| spec-ids | not-measured | Add a probe that breaks a specification link, or make the specification check report it |
| ai-tool-reach | not-measured | Add the adapter of an AI coding tool that a contender reaches and the engine does not |
| tracker-reach | not-measured | Add the adapter of a tracker that a contender reaches and the engine does not |
| elicitation | not-measured | Add a probe of the interview, or add the facilitation that a contender offers |
| change-format | not-measured | Add a probe of a change proposal, or close the gap in the change as a delta |
| wording-checks | not-measured | Add a probe of a vague sentence, or add the wording rule that reports it |
| contradictions | not-measured | Add a probe with two contradicting requirements, or close the gap in the contradiction search |
| terminology-drift | not-measured | Add a probe with two words for one term, or close the gap in the glossary check |
| corpus-meaning | not-measured | Add a probe that needs two distant pages, or add a check that reads the whole corpus |
| tokens | not-measured | Find the step that uses the most tokens, then send the model less in it |
| time-s | not-measured | Find the slowest step, then run its work in parallel or remove its waiting |
| person-minutes | not-measured | Find the step that asks the person most, then merge or remove its questions |
| defects-after-merge | not-measured | Turn each defect found after the merge into a check that stops it before the merge |
| ambiguities-found | not-measured | Add the wording rule or the plan question that finds each ambiguity the run missed |

## Spread

| Contender | Sample | Measure | Median | Low | High | Runs |
| --- | --- | --- | --- | --- | --- | --- |

## Stability

Stable.

## Tokens and cost

| Contender | Tokens | Cost (USD) |
| --- | --- | --- |

## Tracked, not scored

- community: tracked beside the result, not scored
- maturity: tracked beside the result, not scored
