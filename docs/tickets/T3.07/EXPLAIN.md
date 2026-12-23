# 🎫 T3.07: Specification checks: sections, IDs, links, navigation

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec check` reads every page of the specifications folder and runs five structural checks: sections, IDs, links, navigation and flowcharts.
- It prints one line per finding with its page, line, check and message, prints nothing on a clean tree in plain mode, and exits 0, 1 or 2.
- A folder that does not exist is refused, naming `specs.folder`, with exit code 2.
- This repository's own `docs/specs/` is the first tree checked: its findings are listed, not fixed, so a new finding fails a test.

## 🏗️ How it works

1. **The command:** `SpecCheckCommand` is registered under `spec` in [`src/hscaffold/command/spec/spec.py:53`](../../../src/hscaffold/command/spec/spec.py#L53). Its `check` method takes `--folder` and calls the module, with no logic, in [`src/hscaffold/command/spec/check.py:58`](../../../src/hscaffold/command/spec/check.py#L58).
2. **The shared flow:** `SpecCheck` subclasses the new `SpecFlow`, which normalises the folder and reads `harness.yaml`, in [`src/hscaffold/module/spec/flow.py:17`](../../../src/hscaffold/module/spec/flow.py#L17). `SpecFolder` and `SpecPageCreation` now subclass it too.
3. **Reading the tree:** `read` refuses a missing folder, then adds each page to a `SpecTree`, with a progress line on a rich terminal only, in [`src/hscaffold/module/spec/check/check.py:93`](../../../src/hscaffold/module/spec/check/check.py#L93). The tree indexes pages by path and ID in [`src/hscaffold/module/spec/check/tree/tree.py:20`](../../../src/hscaffold/module/spec/check/tree/tree.py#L20), and each page is a parsed `SpecDocument` (headings, links, fences, footer) in [`src/hscaffold/module/spec/check/document/document.py:14`](../../../src/hscaffold/module/spec/check/document/document.py#L14).
4. **The templates:** `_templates` reads the sections of each shipped template once per run, in [`src/hscaffold/module/spec/check/check.py:69`](../../../src/hscaffold/module/spec/check/check.py#L69). The kinds of page are in [`src/hscaffold/module/spec/check/tree/kinds.yaml`](../../../src/hscaffold/module/spec/check/tree/kinds.yaml).
5. **The five checks:** each subclasses `StructuralCheck` ([`base.py:15`](../../../src/hscaffold/module/spec/check/base.py#L15)) and returns `SpecFinding`s:
   - sections, in order and none blank: [`section.py:126`](../../../src/hscaffold/module/spec/check/structure/section.py#L126);
   - IDs, titles, duplicates and cited IDs: [`id.py:238`](../../../src/hscaffold/module/spec/check/structure/id.py#L238);
   - relative links and anchors, remote links left alone: [`link.py:151`](../../../src/hscaffold/module/spec/check/structure/link.py#L151);
   - breadcrumb, status, footer and Contents row: [`navigation.py:147`](../../../src/hscaffold/module/spec/check/structure/navigation.py#L147);
   - Mermaid diagrams of use cases and flows: [`flowchart.py:123`](../../../src/hscaffold/module/spec/check/structure/flowchart.py#L123).
6. **Sorting:** `findings` runs the five checks and sorts by page, line, check order and message, in [`src/hscaffold/module/spec/check/check.py:133`](../../../src/hscaffold/module/spec/check/check.py#L133). The finding itself is a Pydantic model in [`src/hscaffold/model/spec/check/finding/finding.py:20`](../../../src/hscaffold/model/spec/check/finding/finding.py#L20), and the check names are in [`src/hscaffold/model/spec/check/enums.py:8`](../../../src/hscaffold/model/spec/check/enums.py#L8).
7. **The report and exit code:** `SpecCheckReport` prints plain lines or a rich table ([`report.py:122`](../../../src/hscaffold/module/spec/check/report/report.py#L122)); `check` returns `FAILURE` when there is a finding, in [`src/hscaffold/module/spec/check/check.py:154`](../../../src/hscaffold/module/spec/check/check.py#L154). A missing folder and an unreadable page raise errors with exit code 2, in [`src/hscaffold/module/spec/exception/spec_errors.py:52`](../../../src/hscaffold/module/spec/exception/spec_errors.py#L52) and [`:152`](../../../src/hscaffold/module/spec/exception/spec_errors.py#L152).

```mermaid
flowchart LR
    A[SpecCheckCommand] --> B[SpecCheck.read]
    B --> C[SpecTree and SpecDocument]
    C --> D[Five structural checks]
    D --> E[Sorted findings]
    E --> F[SpecCheckReport]
    F --> G[Exit code 0, 1 or 2]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/specs/00-vision/README.md`](../../../docs/specs/00-vision/README.md) | Modified | [32](../../../docs/specs/00-vision/README.md#L32), [88](../../../docs/specs/00-vision/README.md#L88) | +2 | −2 |
| [`docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) | Modified | [26](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md#L26) | +1 | −1 |
| [`docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md`](../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) | Modified | [13](../../../docs/specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md#L13) | +1 | −1 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [26-27](../../../src/hscaffold/command/README.md#L26), [78](../../../src/hscaffold/command/README.md#L78), [133-134](../../../src/hscaffold/command/README.md#L133), [227-236](../../../src/hscaffold/command/README.md#L227), [327-329](../../../src/hscaffold/command/README.md#L327), [356](../../../src/hscaffold/command/README.md#L356), [389-390](../../../src/hscaffold/command/README.md#L389), [425-430](../../../src/hscaffold/command/README.md#L425), [497-499](../../../src/hscaffold/command/README.md#L497) | +30 | −5 |
| [`src/hscaffold/command/spec/check.py`](../../../src/hscaffold/command/spec/check.py) | Added | [1-71](../../../src/hscaffold/command/spec/check.py#L1) | +71 | −0 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [11](../../../src/hscaffold/command/spec/spec.py#L11), [28](../../../src/hscaffold/command/spec/spec.py#L28), [53](../../../src/hscaffold/command/spec/spec.py#L53) | +3 | −1 |
| [`src/hscaffold/model/spec/.graphify/GRAPH_REPORT.md`](../../../src/hscaffold/model/spec/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +29 | −23 |
| [`src/hscaffold/model/spec/.graphify/graph.svg`](../../../src/hscaffold/model/spec/.graphify/graph.svg) | Modified | 🔄 generated | +3150 | −2323 |
| [`src/hscaffold/model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) | Modified | [13](../../../src/hscaffold/model/spec/README.md#L13), [15](../../../src/hscaffold/model/spec/README.md#L15), [22-24](../../../src/hscaffold/model/spec/README.md#L22), [38-39](../../../src/hscaffold/model/spec/README.md#L38), [48](../../../src/hscaffold/model/spec/README.md#L48), [51-53](../../../src/hscaffold/model/spec/README.md#L51), [65-66](../../../src/hscaffold/model/spec/README.md#L65), [88-90](../../../src/hscaffold/model/spec/README.md#L88), [139](../../../src/hscaffold/model/spec/README.md#L139), [149](../../../src/hscaffold/model/spec/README.md#L149), [161-190](../../../src/hscaffold/model/spec/README.md#L161), [197-199](../../../src/hscaffold/model/spec/README.md#L197), [210-225](../../../src/hscaffold/model/spec/README.md#L210), [256](../../../src/hscaffold/model/spec/README.md#L256) | +68 | −20 |
| [`src/hscaffold/model/spec/check/__init__.py`](../../../src/hscaffold/model/spec/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/spec/check/enums.py`](../../../src/hscaffold/model/spec/check/enums.py) | Added | [1-23](../../../src/hscaffold/model/spec/check/enums.py#L1) | +23 | −0 |
| [`src/hscaffold/model/spec/check/finding/__init__.py`](../../../src/hscaffold/model/spec/check/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/spec/check/finding/exception/__init__.py`](../../../src/hscaffold/model/spec/check/finding/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/spec/check/finding/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py`](../../../src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/spec/check/finding/exception/spec_finding_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/spec/check/finding/finding.py`](../../../src/hscaffold/model/spec/check/finding/finding.py) | Added | [1-133](../../../src/hscaffold/model/spec/check/finding/finding.py#L1) | +133 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [19-23](../../../src/hscaffold/module/spec/README.md#L19), [34](../../../src/hscaffold/module/spec/README.md#L34), [40](../../../src/hscaffold/module/spec/README.md#L40), [45](../../../src/hscaffold/module/spec/README.md#L45), [47-51](../../../src/hscaffold/module/spec/README.md#L47), [65-66](../../../src/hscaffold/module/spec/README.md#L65), [102-109](../../../src/hscaffold/module/spec/README.md#L102), [133-134](../../../src/hscaffold/module/spec/README.md#L133), [255-308](../../../src/hscaffold/module/spec/README.md#L255), [315-317](../../../src/hscaffold/module/spec/README.md#L315), [329](../../../src/hscaffold/module/spec/README.md#L329), [333-353](../../../src/hscaffold/module/spec/README.md#L333), [395](../../../src/hscaffold/module/spec/README.md#L395), [415-419](../../../src/hscaffold/module/spec/README.md#L415), [434-444](../../../src/hscaffold/module/spec/README.md#L434), [462-465](../../../src/hscaffold/module/spec/README.md#L462) | +125 | −15 |
| [`src/hscaffold/module/spec/check/__init__.py`](../../../src/hscaffold/module/spec/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/base.py`](../../../src/hscaffold/module/spec/check/base.py) | Added | [1-66](../../../src/hscaffold/module/spec/check/base.py#L1) | +66 | −0 |
| [`src/hscaffold/module/spec/check/check.py`](../../../src/hscaffold/module/spec/check/check.py) | Added | [1-173](../../../src/hscaffold/module/spec/check/check.py#L1) | +173 | −0 |
| [`src/hscaffold/module/spec/check/document/__init__.py`](../../../src/hscaffold/module/spec/check/document/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/document/document.py`](../../../src/hscaffold/module/spec/check/document/document.py) | Added | [1-416](../../../src/hscaffold/module/spec/check/document/document.py#L1) | +416 | −0 |
| [`src/hscaffold/module/spec/check/report/__init__.py`](../../../src/hscaffold/module/spec/check/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/report/report.py`](../../../src/hscaffold/module/spec/check/report/report.py) | Added | [1-138](../../../src/hscaffold/module/spec/check/report/report.py#L1) | +138 | −0 |
| [`src/hscaffold/module/spec/check/structure/__init__.py`](../../../src/hscaffold/module/spec/check/structure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/structure/flowchart.py`](../../../src/hscaffold/module/spec/check/structure/flowchart.py) | Added | [1-138](../../../src/hscaffold/module/spec/check/structure/flowchart.py#L1) | +138 | −0 |
| [`src/hscaffold/module/spec/check/structure/id.py`](../../../src/hscaffold/module/spec/check/structure/id.py) | Added | [1-253](../../../src/hscaffold/module/spec/check/structure/id.py#L1) | +253 | −0 |
| [`src/hscaffold/module/spec/check/structure/link.py`](../../../src/hscaffold/module/spec/check/structure/link.py) | Added | [1-173](../../../src/hscaffold/module/spec/check/structure/link.py#L1) | +173 | −0 |
| [`src/hscaffold/module/spec/check/structure/navigation.py`](../../../src/hscaffold/module/spec/check/structure/navigation.py) | Added | [1-167](../../../src/hscaffold/module/spec/check/structure/navigation.py#L1) | +167 | −0 |
| [`src/hscaffold/module/spec/check/structure/section.py`](../../../src/hscaffold/module/spec/check/structure/section.py) | Added | [1-148](../../../src/hscaffold/module/spec/check/structure/section.py#L1) | +148 | −0 |
| [`src/hscaffold/module/spec/check/tree/__init__.py`](../../../src/hscaffold/module/spec/check/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/check/tree/kinds.yaml`](../../../src/hscaffold/module/spec/check/tree/kinds.yaml) | Added | [1-9](../../../src/hscaffold/module/spec/check/tree/kinds.yaml#L1) | +9 | −0 |
| [`src/hscaffold/module/spec/check/tree/tree.py`](../../../src/hscaffold/module/spec/check/tree/tree.py) | Added | [1-271](../../../src/hscaffold/module/spec/check/tree/tree.py#L1) | +271 | −0 |
| [`src/hscaffold/module/spec/exception/__init__.py`](../../../src/hscaffold/module/spec/exception/__init__.py) | Modified | [8](../../../src/hscaffold/module/spec/exception/__init__.py#L8), [18](../../../src/hscaffold/module/spec/exception/__init__.py#L18), [30](../../../src/hscaffold/module/spec/exception/__init__.py#L30), [40](../../../src/hscaffold/module/spec/exception/__init__.py#L40) | +4 | −0 |
| [`src/hscaffold/module/spec/exception/spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py) | Modified | [12](../../../src/hscaffold/module/spec/exception/spec_errors.py#L12), [51-60](../../../src/hscaffold/module/spec/exception/spec_errors.py#L51), [151-160](../../../src/hscaffold/module/spec/exception/spec_errors.py#L151) | +21 | −1 |
| [`src/hscaffold/module/spec/flow.py`](../../../src/hscaffold/module/spec/flow.py) | Added | [1-103](../../../src/hscaffold/module/spec/flow.py#L1) | +103 | −0 |
| [`src/hscaffold/module/spec/folder/folder.py`](../../../src/hscaffold/module/spec/folder/folder.py) | Modified | [27-28](../../../src/hscaffold/module/spec/folder/folder.py#L27), [37](../../../src/hscaffold/module/spec/folder/folder.py#L37), [93](../../../src/hscaffold/module/spec/folder/folder.py#L93), [275](../../../src/hscaffold/module/spec/folder/folder.py#L275), [removed after 3](../../../src/hscaffold/module/spec/folder/folder.py#L3), [removed after 24](../../../src/hscaffold/module/spec/folder/folder.py#L24), [removed after 41](../../../src/hscaffold/module/spec/folder/folder.py#L41), [removed after 48](../../../src/hscaffold/module/spec/folder/folder.py#L48), [removed after 49](../../../src/hscaffold/module/spec/folder/folder.py#L49), [removed after 61](../../../src/hscaffold/module/spec/folder/folder.py#L61), [removed after 94](../../../src/hscaffold/module/spec/folder/folder.py#L94), [removed after 95](../../../src/hscaffold/module/spec/folder/folder.py#L95), [removed after 103](../../../src/hscaffold/module/spec/folder/folder.py#L103) | +5 | −51 |
| [`src/hscaffold/module/spec/page/creation.py`](../../../src/hscaffold/module/spec/page/creation.py) | Modified | [28](../../../src/hscaffold/module/spec/page/creation.py#L28), [42](../../../src/hscaffold/module/spec/page/creation.py#L42), [83](../../../src/hscaffold/module/spec/page/creation.py#L83), [327](../../../src/hscaffold/module/spec/page/creation.py#L327), [removed after 13](../../../src/hscaffold/module/spec/page/creation.py#L13), [removed after 20](../../../src/hscaffold/module/spec/page/creation.py#L20), [removed after 22](../../../src/hscaffold/module/spec/page/creation.py#L22), [removed after 46](../../../src/hscaffold/module/spec/page/creation.py#L46), [removed after 48](../../../src/hscaffold/module/spec/page/creation.py#L48), [removed after 60](../../../src/hscaffold/module/spec/page/creation.py#L60), [removed after 84](../../../src/hscaffold/module/spec/page/creation.py#L84), [removed after 91](../../../src/hscaffold/module/spec/page/creation.py#L91) | +4 | −52 |
| [`tests/command/spec/test_check.py`](../../../tests/command/spec/test_check.py) | Added | [1-148](../../../tests/command/spec/test_check.py#L1) | +148 | −0 |
| [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py) | Modified | [7](../../../tests/command/spec/test_spec.py#L7), [42-55](../../../tests/command/spec/test_spec.py#L42), [74](../../../tests/command/spec/test_spec.py#L74) | +16 | −0 |
| [`tests/model/spec/check/finding/test_finding.py`](../../../tests/model/spec/check/finding/test_finding.py) | Added | [1-134](../../../tests/model/spec/check/finding/test_finding.py#L1) | +134 | −0 |
| [`tests/model/spec/check/test_enums.py`](../../../tests/model/spec/check/test_enums.py) | Added | [1-35](../../../tests/model/spec/check/test_enums.py#L1) | +35 | −0 |
| [`tests/module/spec/check/document/test_document.py`](../../../tests/module/spec/check/document/test_document.py) | Added | [1-201](../../../tests/module/spec/check/document/test_document.py#L1) | +201 | −0 |
| [`tests/module/spec/check/helpers.py`](../../../tests/module/spec/check/helpers.py) | Added | [1-242](../../../tests/module/spec/check/helpers.py#L1) | +242 | −0 |
| [`tests/module/spec/check/report/test_report.py`](../../../tests/module/spec/check/report/test_report.py) | Added | [1-157](../../../tests/module/spec/check/report/test_report.py#L1) | +157 | −0 |
| [`tests/module/spec/check/repository/known-findings.yaml`](../../../tests/module/spec/check/repository/known-findings.yaml) | Added | [1-361](../../../tests/module/spec/check/repository/known-findings.yaml#L1) | +361 | −0 |
| [`tests/module/spec/check/repository/test_repository.py`](../../../tests/module/spec/check/repository/test_repository.py) | Added | [1-44](../../../tests/module/spec/check/repository/test_repository.py#L1) | +44 | −0 |
| [`tests/module/spec/check/structure/test_flowchart.py`](../../../tests/module/spec/check/structure/test_flowchart.py) | Added | [1-107](../../../tests/module/spec/check/structure/test_flowchart.py#L1) | +107 | −0 |
| [`tests/module/spec/check/structure/test_id.py`](../../../tests/module/spec/check/structure/test_id.py) | Added | [1-243](../../../tests/module/spec/check/structure/test_id.py#L1) | +243 | −0 |
| [`tests/module/spec/check/structure/test_link.py`](../../../tests/module/spec/check/structure/test_link.py) | Added | [1-162](../../../tests/module/spec/check/structure/test_link.py#L1) | +162 | −0 |
| [`tests/module/spec/check/structure/test_navigation.py`](../../../tests/module/spec/check/structure/test_navigation.py) | Added | [1-152](../../../tests/module/spec/check/structure/test_navigation.py#L1) | +152 | −0 |
| [`tests/module/spec/check/structure/test_section.py`](../../../tests/module/spec/check/structure/test_section.py) | Added | [1-120](../../../tests/module/spec/check/structure/test_section.py#L1) | +120 | −0 |
| [`tests/module/spec/check/test_base.py`](../../../tests/module/spec/check/test_base.py) | Added | [1-36](../../../tests/module/spec/check/test_base.py#L1) | +36 | −0 |
| [`tests/module/spec/check/test_check.py`](../../../tests/module/spec/check/test_check.py) | Added | [1-288](../../../tests/module/spec/check/test_check.py#L1) | +288 | −0 |
| [`tests/module/spec/check/test_speed.py`](../../../tests/module/spec/check/test_speed.py) | Added | [1-32](../../../tests/module/spec/check/test_speed.py#L1) | +32 | −0 |
| [`tests/module/spec/check/tree/test_tree.py`](../../../tests/module/spec/check/tree/test_tree.py) | Added | [1-161](../../../tests/module/spec/check/tree/test_tree.py#L1) | +161 | −0 |
| [`tests/module/spec/test_flow.py`](../../../tests/module/spec/test_flow.py) | Added | [1-80](../../../tests/module/spec/test_flow.py#L1) | +80 | −0 |
| **56 files** | | | **+8484** | **−2495** |
<!-- /changes -->

- [`src/hscaffold/command/spec/check.py`](../../../src/hscaffold/command/spec/check.py), [`spec.py`](../../../src/hscaffold/command/spec/spec.py): the new command and its registration, with no logic.
- [`src/hscaffold/model/spec/check/`](../../../src/hscaffold/model/spec/check/): `SpecFinding`, `SpecCheckName` and the finding's exceptions.
- [`src/hscaffold/module/spec/check/`](../../../src/hscaffold/module/spec/check/): the flow, the tree, the parsed document, the five checks and the report.
- [`src/hscaffold/module/spec/flow.py`](../../../src/hscaffold/module/spec/flow.py), [`folder/folder.py`](../../../src/hscaffold/module/spec/folder/folder.py), [`page/creation.py`](../../../src/hscaffold/module/spec/page/creation.py): the folder and config code that `spec init`, `spec new` and `spec check` share moved into `SpecFlow`.
- [`src/hscaffold/module/spec/exception/spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py): `SESpecFolderMissing` and `SESpecPageUnreadable`, both exit code 2.
- READMEs: [`command`](../../../src/hscaffold/command/README.md), [`model/spec`](../../../src/hscaffold/model/spec/README.md) and [`module/spec`](../../../src/hscaffold/module/spec/README.md) describe the check, its flow and the known findings; the graphify reports are redrawn.
- Tests: [`tests/command/spec/test_check.py`](../../../tests/command/spec/test_check.py), [`tests/module/spec/check/`](../../../tests/module/spec/check/) (one file per check, the report, the tree, the document, the speed test and the repository test with [`known-findings.yaml`](../../../tests/module/spec/check/repository/known-findings.yaml)), [`tests/model/spec/check/`](../../../tests/model/spec/check/) and [`tests/module/spec/test_flow.py`](../../../tests/module/spec/test_flow.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/check tests/command/spec tests/model/spec/check -n 2
uv run hscaffold spec check --folder docs/specs
```

The first runs the unit tests and the repository test; the second prints this repository's findings and exits 1.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 14191 passed, 16 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt): the checks pass with the ticket merged onto `origin/develop`.
- [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- The command name `hscaffold spec check`, the exit codes 0, 1 and 2 and the 10 second budget are Proposed in UC-F4-03, S-F4-01 and NFR-PERF-03, and are taken as written there.
- `--path`, `--changed --base`, `--format json`, `--summary` and `specs.checks` are not delivered: they are Proposed and absent from the roadmap row.
- `--folder` is added, as `spec init` and `spec new` already take it, and a missing folder is still reported as `specs.folder`.
- The findings on this repository's `docs/specs/` are listed in `known-findings.yaml` and none is fixed: criterion 9 allows either.
- BR-F4-01 is read literally: every page but a README needs an ID in its file name.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`document.py`](../../../src/hscaffold/module/spec/check/document/document.py), [`test_document.py`](../../../tests/module/spec/check/document/test_document.py) | HTML comments are blanked before inline code is masked. A page that writes a lone `<!--` in inline code and has a `-->` further down loses all the text between them, headings included, and gets false "missing section" findings. Ignore comment markers that sit in inline code. |
| [`link.py`](../../../src/hscaffold/module/spec/check/structure/link.py), [`test_link.py`](../../../tests/module/spec/check/structure/test_link.py) | A target such as `a%00b.md` makes `Path.resolve` raise `ValueError`, and a very long file name can make `Path.exists` raise `OSError`. Either ends the run instead of giving a finding. Treat both as a target that does not exist. |
| [`test_check.py`](../../../tests/module/spec/check/test_check.py), [`helpers.py`](../../../tests/module/spec/check/helpers.py) | The flow is tested with a plain console only, so the `ProgressTracker` branches of `SpecCheck.read` (progress, and the FAILED end on an unreadable page) have no test. Add one interactive run that passes and one that meets an unreadable page. |
| [`test_repository.py`](../../../tests/module/spec/check/repository/test_repository.py), [`known-findings.yaml`](../../../tests/module/spec/check/repository/known-findings.yaml) | The list says a line goes once its page is fixed, but no test fails on an entry that matches nothing any more, so stale entries would hide a breach that comes back. Report stale entries, taking into account that a git-ignored file may exist on a laptop. |
| [`spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py), [`check.py`](../../../src/hscaffold/command/spec/check.py) | With `modules.specs` false the check does not run, yet it exits 1, the code of a breach, as `spec init` and `spec new` do. Ask the owner whether `spec check` should exit 2 there. |
| [`test_speed.py`](../../../tests/module/spec/check/test_speed.py) | The test fails above 15 s, the 50 percent margin of the Measure, and the evidence does not record the time taken. Print or record it, so that the person can compare it with the 10 s target. |
| [`model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) | The links to the module/spec README start with `../../../module/`, which leads to `src/module/` instead of `src/hscaffold/module/`. Use `../../module/spec/README.md`. The fault was there before, and this ticket rewrote one of the lines. |
| [`module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Lines 438 and 439, rewritten by this fix, are 132 and 187 characters long, while the prose around them is wrapped at 120. Wrap them again. |
| [`test_navigation.py`](../../../tests/module/spec/check/structure/test_navigation.py) | `test_an_empty_page_is_reported_at_line_1_and_does_not_end_the_check` (line 106) reads `in [item for item in found]`, a needless copy. Write `in found`, as the last assertion of the same test does. |
