🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F7-01 Rules check report

# 🖥️ S-F7-01 Rules check report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🧭 Purpose

The report of `hscaffold rule check`: for each rule, whether it has its page, its entry and an enforcer that is not an agent's reading, followed by the byte budget with the largest files. The person sees what to fix, rule by rule.

## 📍 Entry points

- `hscaffold rule check`, by hand, in CI, in the done check ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)) and after `hscaffold rule new` ([UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- `hscaffold rule enforce` ([UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)) prints the part for one rule.
- `hscaffold rule budget` prints the last part alone ([UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).

## 🖼️ Mock-up

```text
📏 hscaffold rule check                                           project: acme-shop

Rules  12 in the index, 12 pages, registry rules.registry-path
 RULE        ENFORCERS                       VERDICT
 RULE-1      test, script                    ✅ ok
 RULE-2      test                            ✅ ok
 RULE-3      agent                           ❌ FAIL reading only
 RULE-4      none                            ❌ FAIL unenforced
 RULE-5      test tests/rules/test_old.py    ❌ FAIL path not found
 RULE-6      script                          ❌ FAIL page missing
 PY-1..PY-9  test (pack python)              ✅ ok
 RULE-8      command eslint                  ⚠️ WARN warning, backlog 14 files, was 17
 RULE-9      pattern                         ❌ FAIL does not fail on its broken example
 RULE-10     test                            ❓ ASK no examples, add them?

Index  RULE-7: statement is 5 lines, the limit is 3                              ❌ FAIL

Budget  bytes loaded by every session
 index                   13,204 / 12,000      ❌ FAIL
 all loaded files        44,118 / 48,500      ✅ ok
 largest files
   CLAUDE.md               21,402
   .harness/rules/index    13,204
   AGENTS.md                9,512

❌ 5 findings in rules, 1 in the index, 1 in the budget. 1 warning, 1 question. Exit code 1.
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| `RULE` | Text column | | The rule's ID or a range of the pack's rules |
| `ENFORCERS` | Text column | | The kinds of the enforcers, with the path of a broken one |
| `VERDICT` | Text column | | `ok`, `FAIL`, `WARN` or `ASK`, with the reason in words. `WARN` is a rule that is a warning, with its backlog and how it shrank. `ASK` is a clarification question, for a rule of today's format with no examples |
| Budget lines | Text | | Bytes loaded, the limit, and the verdict |
| `--only <id>` | Option | all rules | Prints one rule |

The command asks nothing.

## 🕹️ Actions

None: it prints and exits. The exit code is 0 when everything passes and non-zero when a finding exists. Warnings, backlogs and questions never change it ([BR-F7-08](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md), [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). A rule of the new rule file format that does not prove itself on its examples is a `FAIL` ([BR-F7-06](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)). `--json` prints the same findings as JSON, and `--budget-only` only the budget part (Proposed).

## ♻️ States

- **Loading:** a one-line progress bar "Reading the rules" on a terminal, nothing without one.
- **Empty:** no rule in the index: `No rules in the index. Add one with hscaffold rule new.`
- **Partial:** a rule whose page is missing is listed with its other findings; the check goes on.
- **Error:** the registry is unreadable: `Registry rules.registry-path is not valid JSON at line 14.` Exit code 2 (Proposed).
- **Warnings:** a rule that is a warning is listed with its backlog, and the exit code is 0 if nothing else fails.
- **Done:** `All 12 rules are enforced and within the budget.` Exit code 0.

## ⌨️ Non-interactive mode

It is the same output with no colour and no progress bar; it never prompts. `--json` gives the findings for CI.

## 📟 Narrow terminals and plain output

Under 80 columns the table drops the `ENFORCERS` detail and keeps `RULE` and `VERDICT`, with the full findings below it, one line for each. With `NO_COLOR` or without a TTY, no colour and no bar. The verdict is written in words, never only in colour. In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

`ok` and `FAIL` are words, not colours; a screen reader reads each row as "RULE-3, enforcers agent, FAIL, reading only". Plain output prints one finding for each line.

## 🔗 Shown in

[UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [FL-F7-01](../../../02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md)
