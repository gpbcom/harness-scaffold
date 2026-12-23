🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🕵️ [F8 QA persona fleet](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F8-01 QA run report

# 🖥️ S-F8-01 QA run report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

- [👤 U06 QA lead](../../../01-users/personas/u06-qa-lead.md)
- [👤 U05 Product owner](../../../01-users/personas/u05-product-owner.md)

## 🧭 Purpose

Shows the result of one fleet run on one release: the status, each persona's verdict, the counts, the coverage, the filed bugs with the command that replays each, and the cost by stage and model.

## 📍 Entry points

- The end of `hscaffold qa run` ([UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md)).
- `hscaffold qa report --run <run-id>` (Proposed), which prints it again from a recorded run.

## 🖼️ Mock-up

```text
 🕵️ QA run 1.4-7c21e0a94b1f-a1                              build sha256:9f3c...e1  degraded: no
 🔒 Release status: BLOCKED (1 open S1 bug on delivered items)

 Personas
   field-technician    ❌ NOT USABLE               1 bug S1, 2 usability issues
   office-manager      ⚠️ USABLE WITH WORKAROUNDS  1 bug S3, 3 usability issues
   customer (indirect) ⏭️ NOT APPLICABLE           no delivered item

 Findings                        new   seen again   close proposed
   bug                             2        1             0
   usability issue                 5        2             0
   ambiguity                       1        0             0
   test defect (not filed)         1        0             0
   not yet delivered               4        -             -

 Coverage    specification 88% (44/50)   rules 91%   personas' journeys 7/8

 Filed through GitHub Projects (cap 50, 8 filed, cap not reached)
   bug-5c0d2f19a7e3b641  S1  UC-A1-04 A closed order refuses new lines     PROJ-132
        replay: hscaffold qa replay bug-5c0d2f19a7e3b641
   bug-a07d11c2e9b4f850  S3  UC-A2-01 The list keeps its filter            PROJ-133
        replay: hscaffold qa replay bug-a07d11c2e9b4f850

 Cost by stage                  tokens   claude-opus   claude-sonnet   claude-haiku
   compile                       182k        182k           -               -
   explore                       911k          -          911k              -
   triage and report             240k        240k           -               -

 Full report: qa/runs/1.4-7c21e0a94b1f-a1/REPORT.md
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Run id | Output | | `<release>-<run-key>-a<attempt>` ([E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md)) |
| Release status | Output | | `PASS`, `PASS WITH FINDINGS`, `BLOCKED` or `ABORTED`; never `PASS` when degraded |
| Persona verdict | Output | | One of the four verdicts, `PROVISIONAL` added when the persona is a draft |
| Findings counts | Output | | By kind; test defects are counted and never filed |
| Coverage | Output | | Delivered items with an accepted scenario over delivered items, plus the other two ratios |
| Filed items | Output | | Fingerprint, severity, specification ID, title, the item reference and the replay command ([E-F8-04](../../../02-functional/f08-qa-persona-fleet/data/e-f8-04-bug-report.md)) |
| Cap line | Output | `qa.max-new-items` | Says whether the cap was reached |
| Cost table | Output | | Tokens by stage and model, from the orchestrator's accounting |

The screen asks nothing. It is a report.

## 🕹️ Actions

None interactive. The person copies a replay command and runs it ([UC-F8-06](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md)), or opens the report file or an item by its reference.

## ♻️ States

- **Loading:** a progress bar per stage while the run goes, as `explore 3/8 personas`, with the orchestrator's two-minute report.
- **Empty:** `No scenario for release 1.4: the manifest lists no new item.` and the status is `PASS`, with `nothing to test`.
- **Partial:** a persona line shows `explore-incomplete` when its agent crashed twice, and the status line says the verdicts are provisional.
- **Error:** `ABORTED (aborted-isolation): canary found, see ISOLATION_INCIDENT.md` or `ABORTED (aborted-env): the product did not answer`. No finding is listed.
- **Cap reached:** `Filed 50 of 63 new items (cap reached): the rest are in the ledger`.
- **Done:** the screen of the mock-up.

## ⌨️ Non-interactive mode

The same text is printed with no colour and no progress bars when there is no TTY or `CI` is set. `--format json` (Proposed) prints [E-F8-03](../../../02-functional/f08-qa-persona-fleet/data/e-f8-03-verdict.md) and the findings as JSON for a pipeline, and the exit code is 0 for `PASS` and `PASS WITH FINDINGS`, 1 for `BLOCKED` and 2 for `ABORTED` (Proposed).

## 📟 Narrow terminals and plain output

Under 80 columns the tables become one line per item, `bug-5c0d...  S1  PROJ-132`, and the replay line goes under it. With `NO_COLOR` set or no TTY, no colour and no box characters are used. The text in the mock-up is the plain form. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

The status is always written in words (`BLOCKED`), never by colour alone, and every symbol has a word beside it. The order is the reading order, so a screen reader reads status, personas, findings, coverage, items, cost. Table cells hold one fact each.

## 🔗 Shown in

- [📝 UC-F8-03](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), [UC-F8-04](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md), [UC-F8-05](../../../02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md), [FL-F8-01](../../../02-functional/f08-qa-persona-fleet/flows/fl-f8-01-qa-run-of-a-release.md).

## ❓ Open questions

- [❓ Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits, which the cost table feeds).

---

⬆️ [Up](README.md)
