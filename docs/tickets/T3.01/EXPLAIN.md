# 🎫 T3.01: Rule index, rule pages and enforcement registry

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold rule new` writes a rule as an index entry with the next free ID and a page with its Rule, Why and Check parts.
- `hscaffold rule enforce` adds or removes an enforcer of a rule in the enforcement registry.
- `hscaffold rule check` prints the rules check report and exits non-zero on an unenforced rule, a reading-only rule, an entry with no page, a page with no entry, a deleted enforcer path or a registry entry for an unknown rule.
- The steps that close a harness gap (fix, test that fails without it, rule with enforcers) are checked and a missing or non-proving test is named.

## 🏗️ How it works

1. **Command:** the `rule` group is registered as a sub-Typer with three commands, and holds no logic, in [`src/hscaffold/commands/rules/rule.py:78`](../../../src/hscaffold/commands/rules/rule.py#L78) with its commands at [`src/hscaffold/commands/rules/rule.py:91`](../../../src/hscaffold/commands/rules/rule.py#L91), [`src/hscaffold/commands/rules/rule.py:116`](../../../src/hscaffold/commands/rules/rule.py#L116) and [`src/hscaffold/commands/rules/rule.py:139`](../../../src/hscaffold/commands/rules/rule.py#L139). It is added to the main application in [`src/hscaffold/commands/hscaffold.py:105`](../../../src/hscaffold/commands/hscaffold.py#L105).
2. **Settings:** each flow reads `harness.yaml` and its optional `rules` section (index path, pages folder, registry path, ID prefix, statement lines limit) through [`src/hscaffold/modules/rules/rules_flow.py:54`](../../../src/hscaffold/modules/rules/rules_flow.py#L54) and [`src/hscaffold/modules/rules/rules_flow.py:72`](../../../src/hscaffold/modules/rules/rules_flow.py#L72). The section is the model [`src/hscaffold/models/config/rules/rules_config.py:21`](../../../src/hscaffold/models/config/rules/rules_config.py#L21), hooked into [`src/hscaffold/models/config/harness_config/harness_config.py:109-122`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L109-122).
3. **Reading and writing text:** every file goes through [`src/hscaffold/modules/rules/rule_text.py:43`](../../../src/hscaffold/modules/rules/rule_text.py#L43) for reads and [`src/hscaffold/modules/rules/rule_text.py:68`](../../../src/hscaffold/modules/rules/rule_text.py#L68) for writes: a temporary file beside the target, then `os.replace`, and nothing is written when the bytes are the same, so a second run changes no file.
4. **Index:** [`src/hscaffold/modules/rules/indexes/index_file.py:117`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L117) parses the index line by line into rule entries, [`src/hscaffold/modules/rules/indexes/index_file.py:203`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L203) takes the next free ID (a retired ID is never reused) and [`src/hscaffold/modules/rules/indexes/index_file.py:218`](../../../src/hscaffold/modules/rules/indexes/index_file.py#L218) appends the entry.
5. **Pages:** [`src/hscaffold/modules/rules/indexes/index_page_file.py:73`](../../../src/hscaffold/modules/rules/indexes/index_page_file.py#L73) renders a page, [`src/hscaffold/modules/rules/indexes/index_page_file.py:89`](../../../src/hscaffold/modules/rules/indexes/index_page_file.py#L89) lists the missing parts and [`src/hscaffold/modules/rules/indexes/index_page_file.py:111`](../../../src/hscaffold/modules/rules/indexes/index_page_file.py#L111) lists the page IDs of a folder.
6. **`rule new`:** [`src/hscaffold/modules/rules/indexes/index_creation.py:124`](../../../src/hscaffold/modules/rules/indexes/index_creation.py#L124) builds the entry and the page models first, so a refusal writes no file, checks the statement limit at [`src/hscaffold/modules/rules/indexes/index_creation.py:102`](../../../src/hscaffold/modules/rules/indexes/index_creation.py#L102), writes the page, then the index, and removes the page again if the index write fails.
7. **Registry:** [`src/hscaffold/modules/rules/registries/registry_file.py:118`](../../../src/hscaffold/modules/rules/registries/registry_file.py#L118) loads `enforcement.json` rule by rule (so a refusal names the rule and the unknown kind), [`src/hscaffold/modules/rules/registries/registry_file.py:154`](../../../src/hscaffold/modules/rules/registries/registry_file.py#L154) saves it. The immutable model is [`src/hscaffold/models/rules/registries/registry.py:17`](../../../src/hscaffold/models/rules/registries/registry.py#L17), changed through [`src/hscaffold/models/rules/registries/registry.py:93`](../../../src/hscaffold/models/rules/registries/registry.py#L93) and [`src/hscaffold/models/rules/registries/registry.py:117`](../../../src/hscaffold/models/rules/registries/registry.py#L117).
8. **`rule enforce`:** [`src/hscaffold/modules/rules/registries/registry_enforcement.py:120`](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py#L120) checks the rule exists in the index, then (to add) validates kind, path, existence and text at [`src/hscaffold/modules/rules/registries/registry_enforcement.py:78`](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py#L78), and only then saves the registry.
9. **`rule check`:** [`src/hscaffold/modules/rules/checks/check.py:164`](../../../src/hscaffold/modules/rules/checks/check.py#L164) reads the index, the registry and the page list once, and builds the findings for pages, enforcers and entries ([`src/hscaffold/modules/rules/checks/check.py:65`](../../../src/hscaffold/modules/rules/checks/check.py#L65), [`src/hscaffold/modules/rules/checks/check.py:98`](../../../src/hscaffold/modules/rules/checks/check.py#L98), [`src/hscaffold/modules/rules/checks/check.py:128`](../../../src/hscaffold/modules/rules/checks/check.py#L128)) into a report model ([`src/hscaffold/models/rules/reports/report.py:1`](../../../src/hscaffold/models/rules/reports/report.py#L1)). An agent enforcer counts as reading only through [`src/hscaffold/models/rules/enums.py:28`](../../../src/hscaffold/models/rules/enums.py#L28).
10. **Report:** [`src/hscaffold/modules/rules/checks/check_report_screen.py:116`](../../../src/hscaffold/modules/rules/checks/check_report_screen.py#L116) prints the RULE, ENFORCERS and VERDICT table, and [`src/hscaffold/modules/rules/checks/check_flow.py:57`](../../../src/hscaffold/modules/rules/checks/check_flow.py#L57) returns the exit code.
11. **Gap check:** [`src/hscaffold/modules/rules/gaps/gap_check.py:54`](../../../src/hscaffold/modules/rules/gaps/gap_check.py#L54) reviews a `GapChange` ([`src/hscaffold/models/rules/gaps/gap_change.py:20`](../../../src/hscaffold/models/rules/gaps/gap_change.py#L20)) and returns findings for a missing fix, a missing test, a test that passes without the fix or an unregistered test. It is built but not wired to a command.

```mermaid
flowchart LR
  C[commands/rules/rule.py] --> N[RuleCreation]
  C --> E[RuleEnforcement]
  C --> K[RuleCheckFlow]
  N --> I[RuleIndexFile + RulePageFile]
  E --> R[EnforcementRegistryFile]
  K --> X[RuleCheck] --> S[RuleReportScreen]
  I --> T[RuleText]
  R --> T
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [24-26](../../../src/hscaffold/commands/README.md#L24), [62-64](../../../src/hscaffold/commands/README.md#L62), [112-115](../../../src/hscaffold/commands/README.md#L112), [226-241](../../../src/hscaffold/commands/README.md#L226), [252-253](../../../src/hscaffold/commands/README.md#L252) | +28 | −5 |
| [`src/hscaffold/commands/hscaffold.py`](../../../src/hscaffold/commands/hscaffold.py) | Modified | [15](../../../src/hscaffold/commands/hscaffold.py#L15), [85-86](../../../src/hscaffold/commands/hscaffold.py#L85), [105](../../../src/hscaffold/commands/hscaffold.py#L105) | +4 | −1 |
| [`src/hscaffold/commands/rules/__init__.py`](../../../src/hscaffold/commands/rules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/commands/rules/rule.py`](../../../src/hscaffold/commands/rules/rule.py) | Added | [1-152](../../../src/hscaffold/commands/rules/rule.py#L1) | +152 | −0 |
| [`src/hscaffold/models/config/README.md`](../../../src/hscaffold/models/config/README.md) | Modified | [49](../../../src/hscaffold/models/config/README.md#L49), [89-92](../../../src/hscaffold/models/config/README.md#L89), [119-124](../../../src/hscaffold/models/config/README.md#L119), [154](../../../src/hscaffold/models/config/README.md#L154), [168](../../../src/hscaffold/models/config/README.md#L168), [175](../../../src/hscaffold/models/config/README.md#L175), [183](../../../src/hscaffold/models/config/README.md#L183), [263-268](../../../src/hscaffold/models/config/README.md#L263), [removed after 215](../../../src/hscaffold/models/config/README.md#L215) | +21 | −4 |
| [`src/hscaffold/models/config/harness_config/harness_config.py`](../../../src/hscaffold/models/config/harness_config/harness_config.py) | Modified | [4](../../../src/hscaffold/models/config/harness_config/harness_config.py#L4), [21](../../../src/hscaffold/models/config/harness_config/harness_config.py#L21), [35](../../../src/hscaffold/models/config/harness_config/harness_config.py#L35), [46](../../../src/hscaffold/models/config/harness_config/harness_config.py#L46), [109-122](../../../src/hscaffold/models/config/harness_config/harness_config.py#L109) | +18 | −1 |
| [`src/hscaffold/models/config/rules/__init__.py`](../../../src/hscaffold/models/config/rules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/config/rules/exceptions/__init__.py`](../../../src/hscaffold/models/config/rules/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/config/rules/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/config/rules/exceptions/rules_config_exceptions.py`](../../../src/hscaffold/models/config/rules/exceptions/rules_config_exceptions.py) | Added | [1-28](../../../src/hscaffold/models/config/rules/exceptions/rules_config_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/models/config/rules/rules_config.py`](../../../src/hscaffold/models/config/rules/rules_config.py) | Added | [1-162](../../../src/hscaffold/models/config/rules/rules_config.py#L1) | +162 | −0 |
| [`src/hscaffold/models/rules/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/rules/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +99 | −0 |
| [`src/hscaffold/models/rules/.graphify/graph.svg`](../../../src/hscaffold/models/rules/.graphify/graph.svg) | Added | 🔄 generated | +5889 | −0 |
| [`src/hscaffold/models/rules/README.md`](../../../src/hscaffold/models/rules/README.md) | Added | [1-271](../../../src/hscaffold/models/rules/README.md#L1) | +271 | −0 |
| [`src/hscaffold/models/rules/__init__.py`](../../../src/hscaffold/models/rules/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/enforcers/__init__.py`](../../../src/hscaffold/models/rules/enforcers/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/enforcers/enforcer.py`](../../../src/hscaffold/models/rules/enforcers/enforcer.py) | Added | [1-93](../../../src/hscaffold/models/rules/enforcers/enforcer.py#L1) | +93 | −0 |
| [`src/hscaffold/models/rules/enforcers/exceptions/__init__.py`](../../../src/hscaffold/models/rules/enforcers/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/rules/enforcers/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/rules/enforcers/exceptions/enforcer_exceptions.py`](../../../src/hscaffold/models/rules/enforcers/exceptions/enforcer_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/rules/enforcers/exceptions/enforcer_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/rules/entries/__init__.py`](../../../src/hscaffold/models/rules/entries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/entries/entry.py`](../../../src/hscaffold/models/rules/entries/entry.py) | Added | [1-189](../../../src/hscaffold/models/rules/entries/entry.py#L1) | +189 | −0 |
| [`src/hscaffold/models/rules/entries/exceptions/__init__.py`](../../../src/hscaffold/models/rules/entries/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/rules/entries/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/rules/entries/exceptions/rule_entry_exceptions.py`](../../../src/hscaffold/models/rules/entries/exceptions/rule_entry_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/rules/entries/exceptions/rule_entry_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/rules/enums.py`](../../../src/hscaffold/models/rules/enums.py) | Added | [1-78](../../../src/hscaffold/models/rules/enums.py#L1) | +78 | −0 |
| [`src/hscaffold/models/rules/findings/__init__.py`](../../../src/hscaffold/models/rules/findings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/findings/exceptions/__init__.py`](../../../src/hscaffold/models/rules/findings/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/rules/findings/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/rules/findings/exceptions/rule_finding_exceptions.py`](../../../src/hscaffold/models/rules/findings/exceptions/rule_finding_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/rules/findings/exceptions/rule_finding_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/rules/findings/finding.py`](../../../src/hscaffold/models/rules/findings/finding.py) | Added | [1-145](../../../src/hscaffold/models/rules/findings/finding.py#L1) | +145 | −0 |
| [`src/hscaffold/models/rules/gaps/__init__.py`](../../../src/hscaffold/models/rules/gaps/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/gaps/exceptions/__init__.py`](../../../src/hscaffold/models/rules/gaps/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/rules/gaps/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/rules/gaps/exceptions/gap_change_exceptions.py`](../../../src/hscaffold/models/rules/gaps/exceptions/gap_change_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/rules/gaps/exceptions/gap_change_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/rules/gaps/gap_change.py`](../../../src/hscaffold/models/rules/gaps/gap_change.py) | Added | [1-145](../../../src/hscaffold/models/rules/gaps/gap_change.py#L1) | +145 | −0 |
| [`src/hscaffold/models/rules/pages/__init__.py`](../../../src/hscaffold/models/rules/pages/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/pages/exceptions/__init__.py`](../../../src/hscaffold/models/rules/pages/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/rules/pages/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/rules/pages/exceptions/rule_page_exceptions.py`](../../../src/hscaffold/models/rules/pages/exceptions/rule_page_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/rules/pages/exceptions/rule_page_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/rules/pages/page.py`](../../../src/hscaffold/models/rules/pages/page.py) | Added | [1-154](../../../src/hscaffold/models/rules/pages/page.py#L1) | +154 | −0 |
| [`src/hscaffold/models/rules/registries/__init__.py`](../../../src/hscaffold/models/rules/registries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/registries/exceptions/__init__.py`](../../../src/hscaffold/models/rules/registries/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/models/rules/registries/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/models/rules/registries/exceptions/enforcement_registry_exceptions.py`](../../../src/hscaffold/models/rules/registries/exceptions/enforcement_registry_exceptions.py) | Added | [1-11](../../../src/hscaffold/models/rules/registries/exceptions/enforcement_registry_exceptions.py#L1) | +11 | −0 |
| [`src/hscaffold/models/rules/registries/registry.py`](../../../src/hscaffold/models/rules/registries/registry.py) | Added | [1-131](../../../src/hscaffold/models/rules/registries/registry.py#L1) | +131 | −0 |
| [`src/hscaffold/models/rules/reports/__init__.py`](../../../src/hscaffold/models/rules/reports/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/rules/reports/exceptions/__init__.py`](../../../src/hscaffold/models/rules/reports/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/rules/reports/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/rules/reports/exceptions/rule_report_exceptions.py`](../../../src/hscaffold/models/rules/reports/exceptions/rule_report_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/rules/reports/exceptions/rule_report_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/rules/reports/report.py`](../../../src/hscaffold/models/rules/reports/report.py) | Added | [1-201](../../../src/hscaffold/models/rules/reports/report.py#L1) | +201 | −0 |
| [`src/hscaffold/modules/rules/README.md`](../../../src/hscaffold/modules/rules/README.md) | Modified | [1-3](../../../src/hscaffold/modules/rules/README.md#L1), [5-10](../../../src/hscaffold/modules/rules/README.md#L5), [12-207](../../../src/hscaffold/modules/rules/README.md#L12) | +205 | −3 |
| [`src/hscaffold/modules/rules/checks/__init__.py`](../../../src/hscaffold/modules/rules/checks/__init__.py) | Added | [1](../../../src/hscaffold/modules/rules/checks/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/modules/rules/checks/check.py`](../../../src/hscaffold/modules/rules/checks/check.py) | Added | [1-218](../../../src/hscaffold/modules/rules/checks/check.py#L1) | +218 | −0 |
| [`src/hscaffold/modules/rules/checks/check_flow.py`](../../../src/hscaffold/modules/rules/checks/check_flow.py) | Added | [1-74](../../../src/hscaffold/modules/rules/checks/check_flow.py#L1) | +74 | −0 |
| [`src/hscaffold/modules/rules/checks/check_report_screen.py`](../../../src/hscaffold/modules/rules/checks/check_report_screen.py) | Added | [1-148](../../../src/hscaffold/modules/rules/checks/check_report_screen.py#L1) | +148 | −0 |
| [`src/hscaffold/modules/rules/exceptions/__init__.py`](../../../src/hscaffold/modules/rules/exceptions/__init__.py) | Added | [1-35](../../../src/hscaffold/modules/rules/exceptions/__init__.py#L1) | +35 | −0 |
| [`src/hscaffold/modules/rules/exceptions/rule_errors.py`](../../../src/hscaffold/modules/rules/exceptions/rule_errors.py) | Added | [1-148](../../../src/hscaffold/modules/rules/exceptions/rule_errors.py#L1) | +148 | −0 |
| [`src/hscaffold/modules/rules/gaps/__init__.py`](../../../src/hscaffold/modules/rules/gaps/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/rules/gaps/gap_check.py`](../../../src/hscaffold/modules/rules/gaps/gap_check.py) | Added | [1-80](../../../src/hscaffold/modules/rules/gaps/gap_check.py#L1) | +80 | −0 |
| [`src/hscaffold/modules/rules/indexes/__init__.py`](../../../src/hscaffold/modules/rules/indexes/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/rules/indexes/index_creation.py`](../../../src/hscaffold/modules/rules/indexes/index_creation.py) | Added | [1-172](../../../src/hscaffold/modules/rules/indexes/index_creation.py#L1) | +172 | −0 |
| [`src/hscaffold/modules/rules/indexes/index_file.py`](../../../src/hscaffold/modules/rules/indexes/index_file.py) | Added | [1-247](../../../src/hscaffold/modules/rules/indexes/index_file.py#L1) | +247 | −0 |
| [`src/hscaffold/modules/rules/indexes/index_page_file.py`](../../../src/hscaffold/modules/rules/indexes/index_page_file.py) | Added | [1-145](../../../src/hscaffold/modules/rules/indexes/index_page_file.py#L1) | +145 | −0 |
| [`src/hscaffold/modules/rules/registries/__init__.py`](../../../src/hscaffold/modules/rules/registries/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/rules/registries/registry_enforcement.py`](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py) | Added | [1-171](../../../src/hscaffold/modules/rules/registries/registry_enforcement.py#L1) | +171 | −0 |
| [`src/hscaffold/modules/rules/registries/registry_file.py`](../../../src/hscaffold/modules/rules/registries/registry_file.py) | Added | [1-167](../../../src/hscaffold/modules/rules/registries/registry_file.py#L1) | +167 | −0 |
| [`src/hscaffold/modules/rules/rule_text.py`](../../../src/hscaffold/modules/rules/rule_text.py) | Added | [1-117](../../../src/hscaffold/modules/rules/rule_text.py#L1) | +117 | −0 |
| [`src/hscaffold/modules/rules/rules_flow.py`](../../../src/hscaffold/modules/rules/rules_flow.py) | Added | [1-101](../../../src/hscaffold/modules/rules/rules_flow.py#L1) | +101 | −0 |
| [`tests/commands/rules/test_rule.py`](../../../tests/commands/rules/test_rule.py) | Added | [1-118](../../../tests/commands/rules/test_rule.py#L1) | +118 | −0 |
| [`tests/commands/test_hscaffold.py`](../../../tests/commands/test_hscaffold.py) | Modified | [59-65](../../../tests/commands/test_hscaffold.py#L59) | +7 | −0 |
| [`tests/conventions/.graphify/GRAPH_REPORT.md`](../../../tests/conventions/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +129 | −0 |
| [`tests/conventions/.graphify/graph.svg`](../../../tests/conventions/.graphify/graph.svg) | Added | 🔄 generated | +11826 | −0 |
| [`tests/conventions/README.md`](../../../tests/conventions/README.md) | Modified | [1-3](../../../tests/conventions/README.md#L1), [5-9](../../../tests/conventions/README.md#L5), [11-15](../../../tests/conventions/README.md#L11), [17-144](../../../tests/conventions/README.md#L17) | +141 | −8 |
| [`tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/__init__.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/__init__.py.txt) | Modified | [6](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/__init__.py.txt#L6), [9](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/__init__.py.txt#L9) | +2 | −1 |
| [`tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/ticket_limit_exceptions.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/ticket_limit_exceptions.py.txt) | Modified | [12-15](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/exceptions/ticket_limit_exceptions.py.txt#L12) | +4 | −0 |
| [`tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt) | Modified | [10](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L10), [19-20](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L19), [22](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L22), [29-30](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L29), [33](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L33), [56-78](../../../tests/conventions/fixtures/clean/src/hscaffold/models/tickets/ticket_limit/ticket_limit.py.txt#L56) | +30 | −1 |
| [`tests/conventions/fixtures/clean/src/hscaffold/modules/rules/__init__.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/modules/rules/__init__.py.txt) | Added | ➖ | +0 | −0 |
| [`tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/__init__.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/__init__.py.txt) | Added | ➖ | +0 | −0 |
| [`tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/index_sample.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/index_sample.py.txt) | Added | [1-5](../../../tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/index_sample.py.txt#L1) | +5 | −0 |
| [`tests/conventions/scanners/names/unit_name.py`](../../../tests/conventions/scanners/names/unit_name.py) | Modified | [40](../../../tests/conventions/scanners/names/unit_name.py#L40) | +1 | −1 |
| [`tests/conventions/scanners/shape/entity_folder.py`](../../../tests/conventions/scanners/shape/entity_folder.py) | Modified | [25](../../../tests/conventions/scanners/shape/entity_folder.py#L25) | +1 | −1 |
| [`tests/models/config/harness_config/test_harness_config.py`](../../../tests/models/config/harness_config/test_harness_config.py) | Modified | [24-25](../../../tests/models/config/harness_config/test_harness_config.py#L24), [298-331](../../../tests/models/config/harness_config/test_harness_config.py#L298) | +36 | −1 |
| [`tests/models/config/rules/test_rules_config.py`](../../../tests/models/config/rules/test_rules_config.py) | Added | [1-151](../../../tests/models/config/rules/test_rules_config.py#L1) | +151 | −0 |
| [`tests/models/rules/enforcers/test_enforcer.py`](../../../tests/models/rules/enforcers/test_enforcer.py) | Added | [1-129](../../../tests/models/rules/enforcers/test_enforcer.py#L1) | +129 | −0 |
| [`tests/models/rules/entries/test_entry.py`](../../../tests/models/rules/entries/test_entry.py) | Added | [1-173](../../../tests/models/rules/entries/test_entry.py#L1) | +173 | −0 |
| [`tests/models/rules/findings/test_finding.py`](../../../tests/models/rules/findings/test_finding.py) | Added | [1-129](../../../tests/models/rules/findings/test_finding.py#L1) | +129 | −0 |
| [`tests/models/rules/gaps/test_gap_change.py`](../../../tests/models/rules/gaps/test_gap_change.py) | Added | [1-123](../../../tests/models/rules/gaps/test_gap_change.py#L1) | +123 | −0 |
| [`tests/models/rules/pages/test_page.py`](../../../tests/models/rules/pages/test_page.py) | Added | [1-144](../../../tests/models/rules/pages/test_page.py#L1) | +144 | −0 |
| [`tests/models/rules/registries/test_registry.py`](../../../tests/models/rules/registries/test_registry.py) | Added | [1-177](../../../tests/models/rules/registries/test_registry.py#L1) | +177 | −0 |
| [`tests/models/rules/reports/test_report.py`](../../../tests/models/rules/reports/test_report.py) | Added | [1-185](../../../tests/models/rules/reports/test_report.py#L1) | +185 | −0 |
| [`tests/models/rules/test_enums.py`](../../../tests/models/rules/test_enums.py) | Added | [1-68](../../../tests/models/rules/test_enums.py#L1) | +68 | −0 |
| [`tests/modules/rules/checks/test_check.py`](../../../tests/modules/rules/checks/test_check.py) | Added | [1-332](../../../tests/modules/rules/checks/test_check.py#L1) | +332 | −0 |
| [`tests/modules/rules/checks/test_check_flow.py`](../../../tests/modules/rules/checks/test_check_flow.py) | Added | [1-144](../../../tests/modules/rules/checks/test_check_flow.py#L1) | +144 | −0 |
| [`tests/modules/rules/checks/test_check_report_screen.py`](../../../tests/modules/rules/checks/test_check_report_screen.py) | Added | [1-202](../../../tests/modules/rules/checks/test_check_report_screen.py#L1) | +202 | −0 |
| [`tests/modules/rules/gaps/test_gap_check.py`](../../../tests/modules/rules/gaps/test_gap_check.py) | Added | [1-124](../../../tests/modules/rules/gaps/test_gap_check.py#L1) | +124 | −0 |
| [`tests/modules/rules/indexes/test_index_creation.py`](../../../tests/modules/rules/indexes/test_index_creation.py) | Added | [1-217](../../../tests/modules/rules/indexes/test_index_creation.py#L1) | +217 | −0 |
| [`tests/modules/rules/indexes/test_index_file.py`](../../../tests/modules/rules/indexes/test_index_file.py) | Added | [1-121](../../../tests/modules/rules/indexes/test_index_file.py#L1) | +121 | −0 |
| [`tests/modules/rules/indexes/test_index_page_file.py`](../../../tests/modules/rules/indexes/test_index_page_file.py) | Added | [1-74](../../../tests/modules/rules/indexes/test_index_page_file.py#L1) | +74 | −0 |
| [`tests/modules/rules/registries/test_registry_enforcement.py`](../../../tests/modules/rules/registries/test_registry_enforcement.py) | Added | [1-201](../../../tests/modules/rules/registries/test_registry_enforcement.py#L1) | +201 | −0 |
| [`tests/modules/rules/registries/test_registry_file.py`](../../../tests/modules/rules/registries/test_registry_file.py) | Added | [1-142](../../../tests/modules/rules/registries/test_registry_file.py#L1) | +142 | −0 |
| [`tests/modules/rules/test_rule_text.py`](../../../tests/modules/rules/test_rule_text.py) | Added | [1-60](../../../tests/modules/rules/test_rule_text.py#L1) | +60 | −0 |
| [`tests/modules/rules/test_rules_flow.py`](../../../tests/modules/rules/test_rules_flow.py) | Added | [1-77](../../../tests/modules/rules/test_rules_flow.py#L1) | +77 | −0 |
| **95 files** | | | **+25415** | **−27** |
<!-- /changes -->

- Models, [`src/hscaffold/models/rules/enums.py:8`](../../../src/hscaffold/models/rules/enums.py#L8) and the sub-folders of `src/hscaffold/models/rules/` ([README](../../../src/hscaffold/models/rules/README.md)): the enforcer, entry, finding, gap change, page, registry and report models, each with its exceptions, and the enums `EnforcerKind` and `FindingKind`.
- [`src/hscaffold/models/config/rules/rules_config.py:21-150`](../../../src/hscaffold/models/config/rules/rules_config.py#L21-150) and [`src/hscaffold/models/config/harness_config/harness_config.py:109-122`](../../../src/hscaffold/models/config/harness_config/harness_config.py#L109-122): the optional `rules` section of `harness.yaml`.
- `src/hscaffold/modules/rules/`: the text I/O ([`rule_text.py`](../../../src/hscaffold/modules/rules/rule_text.py)), the shared flow ([`rules_flow.py`](../../../src/hscaffold/modules/rules/rules_flow.py)), the index and pages ([`indexes/`](../../../src/hscaffold/modules/rules/indexes/index_file.py)), the registry ([`registries/`](../../../src/hscaffold/modules/rules/registries/registry_file.py)), the check and its report ([`checks/`](../../../src/hscaffold/modules/rules/checks/check.py)), the gap check ([`gaps/gap_check.py`](../../../src/hscaffold/modules/rules/gaps/gap_check.py)) and the grouped errors ([`exceptions/rule_errors.py`](../../../src/hscaffold/modules/rules/exceptions/rule_errors.py)).
- [`src/hscaffold/commands/rules/rule.py:17`](../../../src/hscaffold/commands/rules/rule.py#L17) and [`src/hscaffold/commands/hscaffold.py:105`](../../../src/hscaffold/commands/hscaffold.py#L105): the command class and its registration.
- The READMEs of [`commands`](../../../src/hscaffold/commands/README.md), [`models/config`](../../../src/hscaffold/models/config/README.md), [`models/rules`](../../../src/hscaffold/models/rules/README.md) and [`modules/rules`](../../../src/hscaffold/modules/rules/README.md), with their graphs.
- [`tests/conventions/scanners/names/unit_name.py:40`](../../../tests/conventions/scanners/names/unit_name.py#L40) and [`tests/conventions/scanners/shape/entity_folder.py:25`](../../../tests/conventions/scanners/shape/entity_folder.py#L25): two scanner adjustments needed by the new folders. The fixtures [`index_sample.py.txt`](../../../tests/conventions/fixtures/clean/src/hscaffold/modules/rules/indexes/index_sample.py.txt) keep the clean tree passing. The reason for these two scanner edits is not recorded by a worker.
- Tests under `tests/models/rules/`, `tests/models/config/rules/`, `tests/modules/rules/` and `tests/commands/rules/`, mirroring the sources, plus [`tests/commands/test_hscaffold.py`](../../../tests/commands/test_hscaffold.py).

## 🧪 How to test it

```bash
uv run pytest tests/models/rules tests/models/config/rules tests/modules/rules tests/commands -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests && uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 8085 passed, 13 skipped, no warning.
- [mypy](tests-evidences/mypy.txt) and [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): pass.
- [verdict](tests-evidences/verdict.json): `passed: true`.
- [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/models/rules/README.md`](../../../src/hscaffold/models/rules/README.md) | The status note (lines 19-22) says the reader, the writer and the check come with later tickets. T3.01 builds them in [`modules/rules/`](../../../src/hscaffold/modules/rules/README.md): say so and link it. |
| [`check_report_screen.py`](../../../src/hscaffold/modules/rules/checks/check_report_screen.py), [`test_check_report_screen.py`](../../../tests/modules/rules/checks/test_check_report_screen.py) | No narrow-terminal mode: under 80 columns S-F7-01 drops ENFORCERS and lists findings one per line. Verdicts print without icons (ok / FAIL). Add both once the console supports them. |
| [`rule_text.py`](../../../src/hscaffold/modules/rules/rule_text.py), [`test_rule_text.py`](../../../tests/modules/rules/test_rule_text.py) | The temporary file is always `<path>.hscaffold-tmp`, so two concurrent writers can clobber each other. Use a unique name in the same folder (mkstemp) and still leave none behind. |
| [`index_page_file.py`](../../../src/hscaffold/modules/rules/indexes/index_page_file.py), [`test_index_page_file.py`](../../../tests/modules/rules/indexes/test_index_page_file.py) | `ids()` treats every `.md` as a page, so a README file is reported as an unlisted page. Count only stems that match `RuleEntry.ID_PATTERN`. |
| [`registry_file.py`](../../../src/hscaffold/modules/rules/registries/registry_file.py), [`check.py`](../../../src/hscaffold/modules/rules/checks/check.py) | An unknown kind or an entry for an unknown rule is reported without its line, and a duplicate ID stops the check instead of being a finding. Report each with its line (E-F7-01, E-F7-02). |
| [`index_creation.py`](../../../src/hscaffold/modules/rules/indexes/index_creation.py) | `create` asks for statement, why and check before it reads the index, so a malformed index is refused only after the answers. Read and validate the index first. |
| [`src/hscaffold/modules/rules/README.md`](../../../src/hscaffold/modules/rules/README.md) | Line 93 names the Python field `id_prefix`: write the key `rules.id-prefix`. Re-wrap line 95. |
