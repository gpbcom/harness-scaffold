# 🎫 T4.08: Project-management adapter interface

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Defines the project-management adapter interface: 21 operations to create, update, link, move, close and read items, manage milestones, labels and assignees, and file issues.
- Gives the nine frozen Pydantic models the operations exchange, and the error family an adapter raises.
- Ships the "no tool" adapter, registered in the group `hscaffold.pm_tools`, whose every call is a no-op that says so once.
- Ships a lookup that builds the adapter named by `project-management.tool` through the registry, and a contract suite every adapter runs.

## 🏗️ How it works

1. **Models:** every model subclasses [`src/hscaffold/models/pm_adapters/pm_model.py:14-21`](../../../src/hscaffold/models/pm_adapters/pm_model.py#L14-L21), which forbids extra keys, freezes the model and reads and writes kebab-case keys.
2. **Enums:** the five enums (`BoardItemKind`, `FiledIssueKind`, `LinkKind`, `PmCapability`, `TicketState`) are in [`src/hscaffold/models/pm_adapters/enums.py`](../../../src/hscaffold/models/pm_adapters/enums.py).
3. **Column mapping:** [`ColumnMapping.column_for`](../../../src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py#L171) turns a ticket state into the tool's column, and [`state_of`](../../../src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py#L182) does the reverse.
4. **Errors:** [`SEProjectToolError`](../../../src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py#L7) keeps the adapter id and the operation as attributes, and passes the cause and the action as its message (line [`15-27`](../../../src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py#L15-L27)); seven subclasses follow.
5. **The interface:** [`ProjectToolAdapter`](../../../src/hscaffold/adapters/pm/project_tool.py#L25) lists its 21 names in [`OPERATIONS`](../../../src/hscaffold/adapters/pm/project_tool.py#L46) and builds its registry [`CONTRACT`](../../../src/hscaffold/adapters/pm/project_tool.py#L69) from them. `ID` and `DISPLAY_NAME` have no value, so each adapter must set them ([`74-75`](../../../src/hscaffold/adapters/pm/project_tool.py#L74-L75)).
6. **Degrade or fail:** [`_degrade`](../../../src/hscaffold/adapters/pm/project_tool.py#L99) logs a WARNING and returns a `Degradation`, so nothing is dropped silently; [`_error`](../../../src/hscaffold/adapters/pm/project_tool.py#L113) logs at ERROR and returns the error for the caller to raise.
7. **Lookup:** [`PmToolLookup.adapter`](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py#L38) reads `project-management.tool`, asks the registry for it ([`line 54`](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py#L54)), logs the choice at INFO and builds the class. It names no tool.
8. **Registration:** [`pyproject.toml:25-26`](../../../pyproject.toml#L25-L26) declares `none` in the group `hscaffold.pm_tools`.
9. **No tool:** [`NoToolAdapter`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L21) answers every operation through [`_no_op`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L66): it logs the notice at INFO the first time only (`reported` flag, [`75-77`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L75-L77)), then returns a `Degradation`. The four operations that return an empty answer instead are [`check_columns`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L273), [`list_items`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L286), [`find_account`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L296) and [`board_url`](../../../src/hscaffold/adapters/pm/none/no_tool.py#L309).
10. **Contract suite:** [`PmAdapterContract.check_all`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py#L259) runs each check on a fresh adapter. [`check_operations`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py#L65) fails naming the operation and the adapter when one is missing, not callable or abstract. The other checks cover version, create twice, link, move through the mapping, assignee, second claim, filed issue twice and degradations.
11. **Stand-ins:** [`fake_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/fake_pm_tool.py) passes the suite, [`forgetful_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/forgetful_pm_tool.py) breaks a check, and [`incomplete_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py) lacks an operation; [`test_pm_adapter_registration.py`](../../../tests/contracts/pm_adapters/test_pm_adapter_registration.py#L22) loads them through an entry point.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [25-27](../../../pyproject.toml#L25) | +3 | −0 |
| [`src/hscaffold/adapters/pm/README.md`](../../../src/hscaffold/adapters/pm/README.md) | Modified | [1-3](../../../src/hscaffold/adapters/pm/README.md#L1), [5-10](../../../src/hscaffold/adapters/pm/README.md#L5), [12-191](../../../src/hscaffold/adapters/pm/README.md#L12) | +189 | −3 |
| [`src/hscaffold/adapters/pm/none/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/adapters/pm/none/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +44 | −0 |
| [`src/hscaffold/adapters/pm/none/.graphify/graph.svg`](../../../src/hscaffold/adapters/pm/none/.graphify/graph.svg) | Added | 🔄 generated | +1852 | −0 |
| [`src/hscaffold/adapters/pm/none/README.md`](../../../src/hscaffold/adapters/pm/none/README.md) | Added | [1-146](../../../src/hscaffold/adapters/pm/none/README.md#L1) | +146 | −0 |
| [`src/hscaffold/adapters/pm/none/__init__.py`](../../../src/hscaffold/adapters/pm/none/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/adapters/pm/none/no_tool.py`](../../../src/hscaffold/adapters/pm/none/no_tool.py) | Added | [1-317](../../../src/hscaffold/adapters/pm/none/no_tool.py#L1) | +317 | −0 |
| [`src/hscaffold/adapters/pm/pm_tool_lookup.py`](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py) | Added | [1-56](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py#L1) | +56 | −0 |
| [`src/hscaffold/adapters/pm/project_tool.py`](../../../src/hscaffold/adapters/pm/project_tool.py) | Added | [1-421](../../../src/hscaffold/adapters/pm/project_tool.py#L1) | +421 | −0 |
| [`src/hscaffold/models/pm_adapters/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/models/pm_adapters/.graphify/GRAPH_REPORT.md) | Added | 🔄 generated | +120 | −0 |
| [`src/hscaffold/models/pm_adapters/.graphify/graph.svg`](../../../src/hscaffold/models/pm_adapters/.graphify/graph.svg) | Added | 🔄 generated | +8067 | −0 |
| [`src/hscaffold/models/pm_adapters/README.md`](../../../src/hscaffold/models/pm_adapters/README.md) | Added | [1-186](../../../src/hscaffold/models/pm_adapters/README.md#L1) | +186 | −0 |
| [`src/hscaffold/models/pm_adapters/__init__.py`](../../../src/hscaffold/models/pm_adapters/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/pm_adapters/access_checks/__init__.py`](../../../src/hscaffold/models/pm_adapters/access_checks/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/pm_adapters/access_checks/access_check.py`](../../../src/hscaffold/models/pm_adapters/access_checks/access_check.py) | Added | [1-105](../../../src/hscaffold/models/pm_adapters/access_checks/access_check.py#L1) | +105 | −0 |
| [`src/hscaffold/models/pm_adapters/access_checks/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/access_checks/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/pm_adapters/access_checks/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/pm_adapters/access_checks/exceptions/access_check_exceptions.py`](../../../src/hscaffold/models/pm_adapters/access_checks/exceptions/access_check_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/pm_adapters/access_checks/exceptions/access_check_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/pm_adapters/board_items/__init__.py`](../../../src/hscaffold/models/pm_adapters/board_items/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/pm_adapters/board_items/board_item.py`](../../../src/hscaffold/models/pm_adapters/board_items/board_item.py) | Added | [1-345](../../../src/hscaffold/models/pm_adapters/board_items/board_item.py#L1) | +345 | −0 |
| [`src/hscaffold/models/pm_adapters/board_items/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/board_items/exceptions/__init__.py) | Added | [1-35](../../../src/hscaffold/models/pm_adapters/board_items/exceptions/__init__.py#L1) | +35 | −0 |
| [`src/hscaffold/models/pm_adapters/board_items/exceptions/board_item_exceptions.py`](../../../src/hscaffold/models/pm_adapters/board_items/exceptions/board_item_exceptions.py) | Added | [1-59](../../../src/hscaffold/models/pm_adapters/board_items/exceptions/board_item_exceptions.py#L1) | +59 | −0 |
| [`src/hscaffold/models/pm_adapters/column_mappings/__init__.py`](../../../src/hscaffold/models/pm_adapters/column_mappings/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py`](../../../src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py) | Added | [1-194](../../../src/hscaffold/models/pm_adapters/column_mappings/column_mapping.py#L1) | +194 | −0 |
| [`src/hscaffold/models/pm_adapters/column_mappings/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/column_mappings/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/pm_adapters/column_mappings/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/pm_adapters/column_mappings/exceptions/column_mapping_exceptions.py`](../../../src/hscaffold/models/pm_adapters/column_mappings/exceptions/column_mapping_exceptions.py) | Added | [1-31](../../../src/hscaffold/models/pm_adapters/column_mappings/exceptions/column_mapping_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/models/pm_adapters/degradations/__init__.py`](../../../src/hscaffold/models/pm_adapters/degradations/__init__.py) | Added | [1](../../../src/hscaffold/models/pm_adapters/degradations/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/pm_adapters/degradations/degradation.py`](../../../src/hscaffold/models/pm_adapters/degradations/degradation.py) | Added | [1-109](../../../src/hscaffold/models/pm_adapters/degradations/degradation.py#L1) | +109 | −0 |
| [`src/hscaffold/models/pm_adapters/degradations/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/degradations/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/pm_adapters/degradations/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/pm_adapters/degradations/exceptions/degradation_exceptions.py`](../../../src/hscaffold/models/pm_adapters/degradations/exceptions/degradation_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/pm_adapters/degradations/exceptions/degradation_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/pm_adapters/descriptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/descriptions/__init__.py) | Added | [1](../../../src/hscaffold/models/pm_adapters/descriptions/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/pm_adapters/descriptions/description.py`](../../../src/hscaffold/models/pm_adapters/descriptions/description.py) | Added | [1-110](../../../src/hscaffold/models/pm_adapters/descriptions/description.py#L1) | +110 | −0 |
| [`src/hscaffold/models/pm_adapters/descriptions/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/descriptions/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/pm_adapters/descriptions/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/pm_adapters/descriptions/exceptions/tool_description_exceptions.py`](../../../src/hscaffold/models/pm_adapters/descriptions/exceptions/tool_description_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/pm_adapters/descriptions/exceptions/tool_description_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/pm_adapters/enums.py`](../../../src/hscaffold/models/pm_adapters/enums.py) | Added | [1-91](../../../src/hscaffold/models/pm_adapters/enums.py#L1) | +91 | −0 |
| [`src/hscaffold/models/pm_adapters/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/models/pm_adapters/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py`](../../../src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py) | Added | [1-54](../../../src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py#L1) | +54 | −0 |
| [`src/hscaffold/models/pm_adapters/filed_issues/__init__.py`](../../../src/hscaffold/models/pm_adapters/filed_issues/__init__.py) | Added | [1](../../../src/hscaffold/models/pm_adapters/filed_issues/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/pm_adapters/filed_issues/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/filed_issues/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/models/pm_adapters/filed_issues/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/models/pm_adapters/filed_issues/exceptions/filed_issue_exceptions.py`](../../../src/hscaffold/models/pm_adapters/filed_issues/exceptions/filed_issue_exceptions.py) | Added | [1-23](../../../src/hscaffold/models/pm_adapters/filed_issues/exceptions/filed_issue_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/models/pm_adapters/filed_issues/filed_issue.py`](../../../src/hscaffold/models/pm_adapters/filed_issues/filed_issue.py) | Added | [1-117](../../../src/hscaffold/models/pm_adapters/filed_issues/filed_issue.py#L1) | +117 | −0 |
| [`src/hscaffold/models/pm_adapters/item_links/__init__.py`](../../../src/hscaffold/models/pm_adapters/item_links/__init__.py) | Added | [1](../../../src/hscaffold/models/pm_adapters/item_links/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/pm_adapters/item_links/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/item_links/exceptions/__init__.py) | Added | [1-19](../../../src/hscaffold/models/pm_adapters/item_links/exceptions/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/models/pm_adapters/item_links/exceptions/item_link_exceptions.py`](../../../src/hscaffold/models/pm_adapters/item_links/exceptions/item_link_exceptions.py) | Added | [1-27](../../../src/hscaffold/models/pm_adapters/item_links/exceptions/item_link_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/models/pm_adapters/item_links/item_link.py`](../../../src/hscaffold/models/pm_adapters/item_links/item_link.py) | Added | [1-137](../../../src/hscaffold/models/pm_adapters/item_links/item_link.py#L1) | +137 | −0 |
| [`src/hscaffold/models/pm_adapters/pm_model.py`](../../../src/hscaffold/models/pm_adapters/pm_model.py) | Added | [1-22](../../../src/hscaffold/models/pm_adapters/pm_model.py#L1) | +22 | −0 |
| [`src/hscaffold/models/pm_adapters/project_boards/__init__.py`](../../../src/hscaffold/models/pm_adapters/project_boards/__init__.py) | Added | [1](../../../src/hscaffold/models/pm_adapters/project_boards/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/pm_adapters/project_boards/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/project_boards/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/pm_adapters/project_boards/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/pm_adapters/project_boards/exceptions/project_board_exceptions.py`](../../../src/hscaffold/models/pm_adapters/project_boards/exceptions/project_board_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/pm_adapters/project_boards/exceptions/project_board_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/pm_adapters/project_boards/project_board.py`](../../../src/hscaffold/models/pm_adapters/project_boards/project_board.py) | Added | [1-91](../../../src/hscaffold/models/pm_adapters/project_boards/project_board.py#L1) | +91 | −0 |
| [`src/hscaffold/models/pm_adapters/tool_accounts/__init__.py`](../../../src/hscaffold/models/pm_adapters/tool_accounts/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/pm_adapters/tool_accounts/exceptions/__init__.py`](../../../src/hscaffold/models/pm_adapters/tool_accounts/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/models/pm_adapters/tool_accounts/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/models/pm_adapters/tool_accounts/exceptions/tool_account_exceptions.py`](../../../src/hscaffold/models/pm_adapters/tool_accounts/exceptions/tool_account_exceptions.py) | Added | [1-19](../../../src/hscaffold/models/pm_adapters/tool_accounts/exceptions/tool_account_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/models/pm_adapters/tool_accounts/tool_account.py`](../../../src/hscaffold/models/pm_adapters/tool_accounts/tool_account.py) | Added | [1-91](../../../src/hscaffold/models/pm_adapters/tool_accounts/tool_account.py#L1) | +91 | −0 |
| [`tests/adapters/pm/conftest.py`](../../../tests/adapters/pm/conftest.py) | Added | [1-53](../../../tests/adapters/pm/conftest.py#L1) | +53 | −0 |
| [`tests/adapters/pm/none/test_no_tool.py`](../../../tests/adapters/pm/none/test_no_tool.py) | Added | [1-169](../../../tests/adapters/pm/none/test_no_tool.py#L1) | +169 | −0 |
| [`tests/adapters/pm/stub_pm_tool.py`](../../../tests/adapters/pm/stub_pm_tool.py) | Added | [1-282](../../../tests/adapters/pm/stub_pm_tool.py#L1) | +282 | −0 |
| [`tests/adapters/pm/test_pm_tool_lookup.py`](../../../tests/adapters/pm/test_pm_tool_lookup.py) | Added | [1-121](../../../tests/adapters/pm/test_pm_tool_lookup.py#L1) | +121 | −0 |
| [`tests/adapters/pm/test_project_tool.py`](../../../tests/adapters/pm/test_project_tool.py) | Added | [1-117](../../../tests/adapters/pm/test_project_tool.py#L1) | +117 | −0 |
| [`tests/contracts/.graphify/GRAPH_REPORT.md`](../../../tests/contracts/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +64 | −50 |
| [`tests/contracts/.graphify/graph.svg`](../../../tests/contracts/.graphify/graph.svg) | Modified | 🔄 generated | +11354 | −6855 |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | Modified | [18-19](../../../tests/contracts/README.md#L18), [26-28](../../../tests/contracts/README.md#L26), [47-49](../../../tests/contracts/README.md#L47), [51](../../../tests/contracts/README.md#L51), [75-80](../../../tests/contracts/README.md#L75), [136-154](../../../tests/contracts/README.md#L136), [196-207](../../../tests/contracts/README.md#L196), [256-271](../../../tests/contracts/README.md#L256), [289-291](../../../tests/contracts/README.md#L289), [307-310](../../../tests/contracts/README.md#L307), [317-318](../../../tests/contracts/README.md#L317), [352-361](../../../tests/contracts/README.md#L352), [397-402](../../../tests/contracts/README.md#L397) | +87 | −7 |
| [`tests/contracts/pm_adapters/conftest.py`](../../../tests/contracts/pm_adapters/conftest.py) | Added | [1-58](../../../tests/contracts/pm_adapters/conftest.py#L1) | +58 | −0 |
| [`tests/contracts/pm_adapters/fakes/fake_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/fake_pm_tool.py) | Added | [1-231](../../../tests/contracts/pm_adapters/fakes/fake_pm_tool.py#L1) | +231 | −0 |
| [`tests/contracts/pm_adapters/fakes/forgetful_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/forgetful_pm_tool.py) | Added | [1-46](../../../tests/contracts/pm_adapters/fakes/forgetful_pm_tool.py#L1) | +46 | −0 |
| [`tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py`](../../../tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py) | Added | [1-17](../../../tests/contracts/pm_adapters/fakes/incomplete_pm_tool.py#L1) | +17 | −0 |
| [`tests/contracts/pm_adapters/pm_adapter_contract.py`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py) | Added | [1-269](../../../tests/contracts/pm_adapters/pm_adapter_contract.py#L1) | +269 | −0 |
| [`tests/contracts/pm_adapters/test_pm_adapter_contract.py`](../../../tests/contracts/pm_adapters/test_pm_adapter_contract.py) | Added | [1-43](../../../tests/contracts/pm_adapters/test_pm_adapter_contract.py#L1) | +43 | −0 |
| [`tests/contracts/pm_adapters/test_pm_adapter_contract_failures.py`](../../../tests/contracts/pm_adapters/test_pm_adapter_contract_failures.py) | Added | [1-69](../../../tests/contracts/pm_adapters/test_pm_adapter_contract_failures.py#L1) | +69 | −0 |
| [`tests/contracts/pm_adapters/test_pm_adapter_registration.py`](../../../tests/contracts/pm_adapters/test_pm_adapter_registration.py) | Added | [1-54](../../../tests/contracts/pm_adapters/test_pm_adapter_registration.py#L1) | +54 | −0 |
| [`tests/models/pm_adapters/access_checks/test_access_check.py`](../../../tests/models/pm_adapters/access_checks/test_access_check.py) | Added | [1-88](../../../tests/models/pm_adapters/access_checks/test_access_check.py#L1) | +88 | −0 |
| [`tests/models/pm_adapters/board_items/test_board_item.py`](../../../tests/models/pm_adapters/board_items/test_board_item.py) | Added | [1-169](../../../tests/models/pm_adapters/board_items/test_board_item.py#L1) | +169 | −0 |
| [`tests/models/pm_adapters/column_mappings/test_column_mapping.py`](../../../tests/models/pm_adapters/column_mappings/test_column_mapping.py) | Added | [1-112](../../../tests/models/pm_adapters/column_mappings/test_column_mapping.py#L1) | +112 | −0 |
| [`tests/models/pm_adapters/degradations/test_degradation.py`](../../../tests/models/pm_adapters/degradations/test_degradation.py) | Added | [1-76](../../../tests/models/pm_adapters/degradations/test_degradation.py#L1) | +76 | −0 |
| [`tests/models/pm_adapters/descriptions/test_description.py`](../../../tests/models/pm_adapters/descriptions/test_description.py) | Added | [1-87](../../../tests/models/pm_adapters/descriptions/test_description.py#L1) | +87 | −0 |
| [`tests/models/pm_adapters/exceptions/test_project_tool_errors.py`](../../../tests/models/pm_adapters/exceptions/test_project_tool_errors.py) | Added | [1-70](../../../tests/models/pm_adapters/exceptions/test_project_tool_errors.py#L1) | +70 | −0 |
| [`tests/models/pm_adapters/filed_issues/test_filed_issue.py`](../../../tests/models/pm_adapters/filed_issues/test_filed_issue.py) | Added | [1-85](../../../tests/models/pm_adapters/filed_issues/test_filed_issue.py#L1) | +85 | −0 |
| [`tests/models/pm_adapters/item_links/test_item_link.py`](../../../tests/models/pm_adapters/item_links/test_item_link.py) | Added | [1-85](../../../tests/models/pm_adapters/item_links/test_item_link.py#L1) | +85 | −0 |
| [`tests/models/pm_adapters/project_boards/test_project_board.py`](../../../tests/models/pm_adapters/project_boards/test_project_board.py) | Added | [1-74](../../../tests/models/pm_adapters/project_boards/test_project_board.py#L1) | +74 | −0 |
| [`tests/models/pm_adapters/test_enums.py`](../../../tests/models/pm_adapters/test_enums.py) | Added | [1-64](../../../tests/models/pm_adapters/test_enums.py#L1) | +64 | −0 |
| [`tests/models/pm_adapters/tool_accounts/test_tool_account.py`](../../../tests/models/pm_adapters/tool_accounts/test_tool_account.py) | Added | [1-76](../../../tests/models/pm_adapters/tool_accounts/test_tool_account.py#L1) | +76 | −0 |
| **80 files** | | | **+27323** | **−6915** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`25-26`](../../../pyproject.toml#L25-L26): the `hscaffold.pm_tools` entry point of the "no tool" adapter.
- [`src/hscaffold/models/pm_adapters/`](../../../src/hscaffold/models/pm_adapters/enums.py): the base model, the enums, the error family and nine models, one folder each with its exceptions, plus a README and graph.
- [`src/hscaffold/adapters/pm/project_tool.py`](../../../src/hscaffold/adapters/pm/project_tool.py): the abstract interface with its 21 operations and the two helpers.
- [`src/hscaffold/adapters/pm/pm_tool_lookup.py`](../../../src/hscaffold/adapters/pm/pm_tool_lookup.py): the registry lookup that keeps callers free of tool names.
- [`src/hscaffold/adapters/pm/none/`](../../../src/hscaffold/adapters/pm/none/no_tool.py): the no-op adapter, its README and graph; [`src/hscaffold/adapters/pm/README.md`](../../../src/hscaffold/adapters/pm/README.md) is updated.
- [`tests/contracts/pm_adapters/`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py): the contract suite, its three stand-ins and the registration and failure tests; [`tests/contracts/README.md`](../../../tests/contracts/README.md) and its graph are redrawn.
- [`tests/models/pm_adapters/`](../../../tests/models/pm_adapters/test_enums.py): tests of the enums, the errors and every model.
- [`tests/adapters/pm/`](../../../tests/adapters/pm/test_project_tool.py): tests of the interface, the lookup and the no-tool adapter, with a stub tool.

## 🧪 How to test it

```bash
uv run pytest tests/models/pm_adapters tests/adapters/pm tests/contracts/pm_adapters -n 2
uv run pytest tests/conventions -n 2
uv run mypy src tests
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed.
- [pytest](tests-evidences/pytest.txt): 8960 passed, 13 skipped.
- [Harness pytest](tests-evidences/pytest-harness.txt): 3184 passed.
- [mypy](tests-evidences/mypy.txt): no issues in 1454 source files.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): no issues.
- [Folder limit with open tickets](tests-evidences/structure-with-open-tickets.txt): passes.
- [Merge onto develop](tests-evidences/onto-develop.txt) and [ticket references](tests-evidences/ticket-refs.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`project_tool_errors.py`](../../../src/hscaffold/models/pm_adapters/exceptions/project_tool_errors.py), [`pm/README.md`](../../../src/hscaffold/adapters/pm/README.md), [`test_project_tool_errors.py`](../../../tests/models/pm_adapters/exceptions/test_project_tool_errors.py) | `str(SEProjectToolError)` gives only the cause and the action. The adapter and operation are attributes and appear in the ERROR log, not in the message. Put them in the message, or reword the pm README bullet that says the error tells the tool, the operation, the cause and what to do. |
| [`pm_adapter_contract.py`](../../../tests/contracts/pm_adapters/pm_adapter_contract.py), [`test_pm_adapter_contract.py`](../../../tests/contracts/pm_adapters/test_pm_adapter_contract.py) | Three checks are missing: no token in an answer, a log line or an error (can wait for T4.01); `unassign` clearing the assignee; `check_second_claim` claims the first account is accepted again but never asserts it. |
| [`no_tool.py`](../../../src/hscaffold/adapters/pm/none/no_tool.py) | `list_items` returns an empty list, not the state of the roadmap files. Record it so the files-only board (REQ-T04-06 AC3) picks it up. |
| [`board_item.py`](../../../src/hscaffold/models/pm_adapters/board_items/board_item.py) | The Attributes entry for `column` says `(TicketState)`, but the field is `Optional[TicketState]`. |
| [`src/hscaffold/adapters/README.md`](../../../src/hscaffold/adapters/README.md) | The parent README still fails `readmes.py check`. Bring it to the root README's shape. |
| [`none/README.md`](../../../src/hscaffold/adapters/pm/none/README.md) | Double backticks in Markdown prose render the same; single backticks would match the root README. |
