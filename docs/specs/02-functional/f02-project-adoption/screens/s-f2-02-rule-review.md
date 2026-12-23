🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F2-02 Rule review

# 🖥️ S-F2-02 Rule review

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

Let the maintainer see each proposed rule with its sources and enforcers and confirm, edit or reject it, before anything is installed.

## 📍 Entry points

`hscaffold adopt` after the extractions, and `hscaffold adopt --review` (Proposed flag). Shown by [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## 🖼️ Mock-up

```text
🔍 hscaffold adopt                                                 acme-api  [2/4 Review]
------------------------------------------------------------------------------------------
42 rules: 18 confirmed, 0 edited, 0 rejected, 24 waiting.   Unenforced: 9.   Conflicts: 1

Group: CLAUDE.md and AI tool files (14)
 >[ ] AR-01  Every class has a docstring.                      CLAUDE.md:42           [unenforced]
  [x] AR-02  Lines are at most 120 characters.                 CLAUDE.md:51, pyproject.toml:38
                                                               enforced by ruff line-length
Group: Linter and formatter (12)
  [ ] AR-15  Python code passes mypy in strict mode.           pyproject.toml:61      enforced
Group: CI, hooks, owners (7)
  [ ] AR-27  Changes under docs/ are reviewed by docs team.    .github/CODEOWNERS:3   enforced
Group: Inferred (Proposed) (9)
  [ ] AR-35  (Proposed) Services have one class per file.      src/service/customers/customer.py
                                                               and 4 more files        [unenforced]
⚠️ Conflict: AR-09 line length 100 (CLAUDE.md:7) and AR-02 line length 120.
   Decide before continuing.

[Space] mark  [c] confirm  [e] edit  [r] reject  [m] merge  [a] confirm group  [Enter] details
[s] summary   [q] save and quit
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Rule row | Selectable line | Undecided | Shows id, statement, citation, enforcement |
| Edit statement | Text | The current statement | Not empty, one sentence, no secret ([E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)) |
| Confirm group | Choice | None | Applies to the rules of the group that have no conflict |
| Summary confirmation | Yes or no | No | Required before [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) |

## 🕹️ Actions

- `Space` marks, `c` confirms, `r` rejects, `e` edits, `m` merges two marked rules, `a` confirms a group, `Enter` opens the details (all sources, excerpts, enforcers).
- `s` shows the summary and asks to continue to the installation. `q` saves the review file and quits.
- Every action is saved to the review file at once ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [BR-F2-03](../../../02-functional/f02-project-adoption/business-rules/br-f2-03-an-inferred-convention-stays-proposed-until-confirmed.md)).

## ♻️ States

- **Loading:** `Merging rules from 4 sources...` with a progress bar.
- **Empty:** `No rule was found. The harness will be installed with the rules of its language packs.`
- **Partial:** rules still waiting count at the top; `s` warns that waiting rules will not be installed.
- **Error:** `The statement cannot be empty.` or `review.yaml line 12: unknown status "maybe". Allowed: confirmed, edited, rejected.`
- **Done:** every rule decided and the summary confirmed.

## ⌨️ Non-interactive mode

Nothing is asked. The decisions are read from `.hscaffold/adoption/review.yaml` (Proposed). Undecided rules are not installed, and the output names how many wait: `18 rules confirmed, 24 waiting for review. Run "hscaffold adopt --review".` ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md))

## 📟 Narrow terminals and plain output

Under 80 columns each rule takes two lines: statement, then citation and state. Without a TTY the screen is a numbered list in plain text. `NO_COLOR` keeps `[x]`, `[unenforced]` and `(Proposed)` as text ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

"unenforced", "(Proposed)", "conflict" and the decision are words, never colour alone. Every action has a key and a printed help line. The screen reads top to bottom as a list.

## 🔗 Shown in

[UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md), [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md), [FL-F2-01](../../../02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).

## ❓ Open questions

None.

---

⬅️ [S-F2-01 Scan results](s-f2-01-scan-results.md) · ⬆️ [Up](README.md) · ➡️ [S-F2-03 Adoption report](s-f2-03-adoption-report.md)
