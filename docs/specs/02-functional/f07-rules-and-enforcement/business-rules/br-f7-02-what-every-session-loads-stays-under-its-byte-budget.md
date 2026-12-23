🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F7-02 What every session loads stays under its byte budget

# 📏 BR-F7-02 What every session loads stays under its byte budget

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

What every session loads, the rule index and the instruction files and rule files that tools read at every start, stays under a byte budget, with a separate smaller limit for the index.

## 💭 Why

Every session, the main one and each step of a run, reads those files whether or not a rule applies. In SimpleERP, the rules' full text cost every agent step of its first phase tens of thousands of bytes, and moving the full text into one page for each rule, read when the rule applies, cut it (its TKT-22). The budget keeps it from growing back.

## 🔎 Examples

| Case | Result |
| --- | --- |
| Index 9,000 bytes, all loaded files 40,000 bytes, with the limits 12,000 and 48,500 | Passes |
| Index 13,000 bytes, with an index limit of 12,000 | Fails, names the index |
| A new rule page of 60,000 bytes, listed in the index | Passes: pages are not loaded by every session |
| All loaded files 49,000 bytes, with a limit of 48,500 | Fails, names the largest files |
| The same files with CRLF line ends on Windows | The same count as on Linux: line ends are counted as LF |

The limits 48,500 and 12,000 are SimpleERP's. Those of a new project are set by ticket T3.04 as an assumption, for the owner to confirm (Proposed).

## 📍 Applies to

[UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md); entity [E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md). Checked by `hscaffold rule check` ([S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)).

## 🚧 Exceptions

A person may raise a limit and must write the reason in `rules.budget.reason` (Proposed). No agent raises it alone.

## 🎛️ Configurable

Yes: `rules.budget.session-bytes` and `rules.budget.index-bytes` (Proposed keys). The check itself cannot be switched off.

## ❓ Open questions

None: the value is an assumption of T3.04, not an open question.

---

⬅️ [BR-F7-01 Every rule has an enforcer that is not only an agent's reading](br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) · ⬆️ [Up](README.md) · ➡️ [BR-F7-03 A hook never fails on a missing tool](br-f7-03-a-hook-never-fails-on-a-missing-tool.md)
