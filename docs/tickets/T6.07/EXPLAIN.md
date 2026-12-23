# 🎫 T6.07: Customer issue forms and the approval label

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Renders the host's customer issue forms (GitHub YAML forms and a `config.yml`, GitLab Markdown templates) as managed files, and reports what a host could not render.
- Files a customer issue with its kind label, and with the approval label when an agent files it, then puts it in the first column of the board without failing when the board is down.
- Refuses an agent the removal of the approval label, logs the refusal, and lets an issue be planned once a person has removed it.
- Keeps the forms through `upgrade`, under the same manifest gate as the pipeline.

## 🏗️ How it works

1. **Labels and colours** come from the new `board-issue` section of the catalogue, [`src/hscaffold/conf/app.yaml:7988-7996`](../../../src/hscaffold/conf/app.yaml#L7988-L7996), read by the model [`IssueLabels`](../../../src/hscaffold/model/module/board/issue/label/label.py#L19), whose validators ([`label.py:62`](../../../src/hscaffold/model/module/board/issue/label/label.py#L62), [`label.py:86`](../../../src/hscaffold/model/module/board/issue/label/label.py#L86)) fall back to the default for `None`.
2. **Rendering:** `IssueFormRender._collect` asks the host adapter for `issue_form_files()`. A degradation becomes a report with no file ([`form.py:114`](../../../src/hscaffold/module/board/issue/form/form.py#L114)). Otherwise `_sources` adds the files beside each listed template ([`form.py:87`](../../../src/hscaffold/module/board/issue/form/form.py#L87)), `_values` builds the fill values ([`form.py:57`](../../../src/hscaffold/module/board/issue/form/form.py#L57)) and each template is filled ([`form.py:139`](../../../src/hscaffold/module/board/issue/form/form.py#L139)). A form with a missing placeholder is skipped with its reason, never guessed.
3. **Public calls:** `render` gives the texts and origins ([`form.py:155`](../../../src/hscaffold/module/board/issue/form/form.py#L155)) and `report` gives the [`IssueFormReport`](../../../src/hscaffold/model/module/board/issue/report/report.py#L18) ([`form.py:169`](../../../src/hscaffold/module/board/issue/form/form.py#L169)).
4. **Setup:** `StepFiles.render_issue_forms` merges the overrides ([`file.py:297`](../../../src/hscaffold/module/setup/generation/step/file/file.py#L297)) and the CI step writes them after the pipeline ([`performer.py:150`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L150), [`performer.py:189`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L189)).
5. **Upgrade:** `ScopeRender._pipeline` renders the forms again when the manifest lists a pipeline ([`render.py:139-162`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L139-L162)), so they are not reported as removed.
6. **Filing:** `CustomerIssueFiling.file` adds the approval label only when the caller is an agent ([`filing.py:119`](../../../src/hscaffold/module/board/issue/filing/filing.py#L119)), ensures the labels ([`filing.py:63`](../../../src/hscaffold/module/board/issue/filing/filing.py#L63)), creates the issue and turns a host failure into `SEIssueFilingFailed` ([`filing.py:124`](../../../src/hscaffold/module/board/issue/filing/filing.py#L124)).
7. **Board:** `_board` moves the issue to the backlog and returns the problem as text instead of raising ([`filing.py:75`](../../../src/hscaffold/module/board/issue/filing/filing.py#L75)); the result is a [`FiledCustomerIssue`](../../../src/hscaffold/model/module/board/issue/filed/filed.py#L20).
8. **Approval:** `IssueApproval.remove` runs the guard before the tool call ([`approval.py:78`](../../../src/hscaffold/module/board/issue/approval/approval.py#L78)). `ApprovalLabelGuard.check_removal` refuses an agent and logs at `ERROR` ([`label.py:53`](../../../src/hscaffold/extension/adapter/git/label/label.py#L53)). `plannable` is true once the label is gone ([`approval.py:55`](../../../src/hscaffold/module/board/issue/approval/approval.py#L55)).

```mermaid
flowchart LR
    A[IssueFormRender] --> B[Host adapter issue_form_files]
    A --> C[Setup CI step]
    A --> D[Upgrade ScopeRender]
    E[CustomerIssueFiling] --> F[Host create_issue]
    E --> G[Board move_item]
    H[IssueApproval] --> I[ApprovalLabelGuard]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [267-296](../../../src/hscaffold/conf/README.md#L267) | +30 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [7988-7996](../../../src/hscaffold/conf/app.yaml#L7988) | +9 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml) | Modified | [9-10](../../../src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml#L9), [19-23](../../../src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml#L19), [31-40](../../../src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml#L31) | +17 | −1 |
| [`src/hscaffold/conf/templates/adapter/git/github/form/config.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/config.yml) | Added | [1-5](../../../src/hscaffold/conf/templates/adapter/git/github/form/config.yml#L1) | +5 | −0 |
| [`src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml) | Modified | [9-10](../../../src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml#L9) | +2 | −1 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md) | Modified | [2-4](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md#L2), [31](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md#L31) | +4 | −2 |
| [`src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md) | Modified | [2-4](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md#L2), [24](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md#L24) | +4 | −2 |
| [`src/hscaffold/extension/adapter/git/README.md`](../../../src/hscaffold/extension/adapter/git/README.md) | Modified | [112](../../../src/hscaffold/extension/adapter/git/README.md#L112), [142-145](../../../src/hscaffold/extension/adapter/git/README.md#L142), [213](../../../src/hscaffold/extension/adapter/git/README.md#L213) | +6 | −1 |
| [`src/hscaffold/extension/adapter/git/label/__init__.py`](../../../src/hscaffold/extension/adapter/git/label/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/git/label/label.py`](../../../src/hscaffold/extension/adapter/git/label/label.py) | Added | [1-61](../../../src/hscaffold/extension/adapter/git/label/label.py#L1) | +61 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [31-35](../../../src/hscaffold/model/module/board/README.md#L31), [65-68](../../../src/hscaffold/model/module/board/README.md#L65), [78](../../../src/hscaffold/model/module/board/README.md#L78), [99-104](../../../src/hscaffold/model/module/board/README.md#L99), [241-251](../../../src/hscaffold/model/module/board/README.md#L241) | +27 | −0 |
| [`src/hscaffold/model/module/board/issue/__init__.py`](../../../src/hscaffold/model/module/board/issue/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/issue/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/issue/enums.py`](../../../src/hscaffold/model/module/board/issue/enums.py) | Added | [1-17](../../../src/hscaffold/model/module/board/issue/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/board/issue/filed/__init__.py`](../../../src/hscaffold/model/module/board/issue/filed/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/issue/filed/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/issue/filed/exception/__init__.py`](../../../src/hscaffold/model/module/board/issue/filed/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/board/issue/filed/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/board/issue/filed/exception/filed_customer_issue_exceptions.py`](../../../src/hscaffold/model/module/board/issue/filed/exception/filed_customer_issue_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/board/issue/filed/exception/filed_customer_issue_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/board/issue/filed/filed.py`](../../../src/hscaffold/model/module/board/issue/filed/filed.py) | Added | [1-132](../../../src/hscaffold/model/module/board/issue/filed/filed.py#L1) | +132 | −0 |
| [`src/hscaffold/model/module/board/issue/label/__init__.py`](../../../src/hscaffold/model/module/board/issue/label/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/issue/label/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/issue/label/exception/__init__.py`](../../../src/hscaffold/model/module/board/issue/label/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/board/issue/label/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/board/issue/label/exception/issue_labels_exceptions.py`](../../../src/hscaffold/model/module/board/issue/label/exception/issue_labels_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/board/issue/label/exception/issue_labels_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/issue/label/label.py`](../../../src/hscaffold/model/module/board/issue/label/label.py) | Added | [1-155](../../../src/hscaffold/model/module/board/issue/label/label.py#L1) | +155 | −0 |
| [`src/hscaffold/model/module/board/issue/report/__init__.py`](../../../src/hscaffold/model/module/board/issue/report/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/issue/report/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/issue/report/exception/__init__.py`](../../../src/hscaffold/model/module/board/issue/report/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/board/issue/report/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/board/issue/report/exception/issue_form_report_exceptions.py`](../../../src/hscaffold/model/module/board/issue/report/exception/issue_form_report_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/board/issue/report/exception/issue_form_report_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/issue/report/report.py`](../../../src/hscaffold/model/module/board/issue/report/report.py) | Added | [1-120](../../../src/hscaffold/model/module/board/issue/report/report.py#L1) | +120 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [21-25](../../../src/hscaffold/module/board/README.md#L21), [54](../../../src/hscaffold/module/board/README.md#L54), [73-76](../../../src/hscaffold/module/board/README.md#L73), [99-142](../../../src/hscaffold/module/board/README.md#L99), [314-326](../../../src/hscaffold/module/board/README.md#L314), [454-458](../../../src/hscaffold/module/board/README.md#L454), [removed after 64](../../../src/hscaffold/module/board/README.md#L64) | +72 | −6 |
| [`src/hscaffold/module/board/issue/__init__.py`](../../../src/hscaffold/module/board/issue/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/issue/approval/__init__.py`](../../../src/hscaffold/module/board/issue/approval/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/issue/approval/approval.py`](../../../src/hscaffold/module/board/issue/approval/approval.py) | Added | [1-81](../../../src/hscaffold/module/board/issue/approval/approval.py#L1) | +81 | −0 |
| [`src/hscaffold/module/board/issue/exception/__init__.py`](../../../src/hscaffold/module/board/issue/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/module/board/issue/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/module/board/issue/exception/issue_errors.py`](../../../src/hscaffold/module/board/issue/exception/issue_errors.py) | Added | [1-38](../../../src/hscaffold/module/board/issue/exception/issue_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/module/board/issue/filing/__init__.py`](../../../src/hscaffold/module/board/issue/filing/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/issue/filing/filing.py`](../../../src/hscaffold/module/board/issue/filing/filing.py) | Added | [1-146](../../../src/hscaffold/module/board/issue/filing/filing.py#L1) | +146 | −0 |
| [`src/hscaffold/module/board/issue/form/__init__.py`](../../../src/hscaffold/module/board/issue/form/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/board/issue/form/form.py`](../../../src/hscaffold/module/board/issue/form/form.py) | Added | [1-180](../../../src/hscaffold/module/board/issue/form/form.py#L1) | +180 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [216-219](../../../src/hscaffold/module/lifecycle/README.md#L216) | +4 | −0 |
| [`src/hscaffold/module/lifecycle/upgrade/render/render.py`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py) | Modified | [26](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L26), [53](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L53), [142](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L142), [148-151](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L148), [159-162](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L159) | +11 | −1 |
| [`src/hscaffold/module/setup/README.md`](../../../src/hscaffold/module/setup/README.md) | Modified | [532](../../../src/hscaffold/module/setup/README.md#L532) | +1 | −0 |
| [`src/hscaffold/module/setup/generation/step/file/file.py`](../../../src/hscaffold/module/setup/generation/step/file/file.py) | Modified | [30](../../../src/hscaffold/module/setup/generation/step/file/file.py#L30), [297-313](../../../src/hscaffold/module/setup/generation/step/file/file.py#L297) | +18 | −0 |
| [`src/hscaffold/module/setup/generation/step/performer/performer.py`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py) | Modified | [150-162](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L150), [189](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L189) | +14 | −0 |
| [`tests/extension/adapter/git/label/test_label.py`](../../../tests/extension/adapter/git/label/test_label.py) | Added | [1-66](../../../tests/extension/adapter/git/label/test_label.py#L1) | +66 | −0 |
| [`tests/model/module/board/issue/filed/test_filed.py`](../../../tests/model/module/board/issue/filed/test_filed.py) | Added | [1-104](../../../tests/model/module/board/issue/filed/test_filed.py#L1) | +104 | −0 |
| [`tests/model/module/board/issue/label/test_label.py`](../../../tests/model/module/board/issue/label/test_label.py) | Added | [1-117](../../../tests/model/module/board/issue/label/test_label.py#L1) | +117 | −0 |
| [`tests/model/module/board/issue/report/test_report.py`](../../../tests/model/module/board/issue/report/test_report.py) | Added | [1-100](../../../tests/model/module/board/issue/report/test_report.py#L1) | +100 | −0 |
| [`tests/model/module/board/issue/test_enums.py`](../../../tests/model/module/board/issue/test_enums.py) | Added | [1-29](../../../tests/model/module/board/issue/test_enums.py#L1) | +29 | −0 |
| [`tests/module/board/issue/approval/stand_in_tool.py`](../../../tests/module/board/issue/approval/stand_in_tool.py) | Added | [1-118](../../../tests/module/board/issue/approval/stand_in_tool.py#L1) | +118 | −0 |
| [`tests/module/board/issue/approval/test_approval.py`](../../../tests/module/board/issue/approval/test_approval.py) | Added | [1-73](../../../tests/module/board/issue/approval/test_approval.py#L1) | +73 | −0 |
| [`tests/module/board/issue/exception/test_issue_errors.py`](../../../tests/module/board/issue/exception/test_issue_errors.py) | Added | [1-39](../../../tests/module/board/issue/exception/test_issue_errors.py#L1) | +39 | −0 |
| [`tests/module/board/issue/filing/conftest.py`](../../../tests/module/board/issue/filing/conftest.py) | Added | [1-26](../../../tests/module/board/issue/filing/conftest.py#L1) | +26 | −0 |
| [`tests/module/board/issue/filing/stand_in_host.py`](../../../tests/module/board/issue/filing/stand_in_host.py) | Added | [1-50](../../../tests/module/board/issue/filing/stand_in_host.py#L1) | +50 | −0 |
| [`tests/module/board/issue/filing/stand_in_tool.py`](../../../tests/module/board/issue/filing/stand_in_tool.py) | Added | [1-119](../../../tests/module/board/issue/filing/stand_in_tool.py#L1) | +119 | −0 |
| [`tests/module/board/issue/filing/test_filing.py`](../../../tests/module/board/issue/filing/test_filing.py) | Added | [1-142](../../../tests/module/board/issue/filing/test_filing.py#L1) | +142 | −0 |
| [`tests/module/board/issue/form/form/conftest.py`](../../../tests/module/board/issue/form/form/conftest.py) | Added | [1-31](../../../tests/module/board/issue/form/form/conftest.py#L1) | +31 | −0 |
| [`tests/module/board/issue/form/form/test_github.py`](../../../tests/module/board/issue/form/form/test_github.py) | Added | [1-177](../../../tests/module/board/issue/form/form/test_github.py#L1) | +177 | −0 |
| [`tests/module/board/issue/form/form/test_gitlab.py`](../../../tests/module/board/issue/form/form/test_gitlab.py) | Added | [1-53](../../../tests/module/board/issue/form/form/test_gitlab.py#L1) | +53 | −0 |
| [`tests/module/board/issue/form/form/test_off.py`](../../../tests/module/board/issue/form/form/test_off.py) | Added | [1-38](../../../tests/module/board/issue/form/form/test_off.py#L1) | +38 | −0 |
| [`tests/module/board/issue/form/test_template.py`](../../../tests/module/board/issue/form/test_template.py) | Added | [1-70](../../../tests/module/board/issue/form/test_template.py#L1) | +70 | −0 |
| [`tests/module/lifecycle/upgrade/render/test_pipeline.py`](../../../tests/module/lifecycle/upgrade/render/test_pipeline.py) | Modified | [39-45](../../../tests/module/lifecycle/upgrade/render/test_pipeline.py#L39), [83-94](../../../tests/module/lifecycle/upgrade/render/test_pipeline.py#L83) | +19 | −0 |
| [`tests/module/setup/generation/step/file/test_issue_form.py`](../../../tests/module/setup/generation/step/file/test_issue_form.py) | Added | [1-100](../../../tests/module/setup/generation/step/file/test_issue_form.py#L1) | +100 | −0 |
| [`tests/module/setup/generation/step/performer/test_issue_form.py`](../../../tests/module/setup/generation/step/performer/test_issue_form.py) | Added | [1-84](../../../tests/module/setup/generation/step/performer/test_issue_form.py#L1) | +84 | −0 |
| [`tests/module/setup/generation/step/performer/test_performer.py`](../../../tests/module/setup/generation/step/performer/test_performer.py) | Modified | [104](../../../tests/module/setup/generation/step/performer/test_performer.py#L104), [107-117](../../../tests/module/setup/generation/step/performer/test_performer.py#L107) | +12 | −1 |
| **61 files** | | | **+2846** | **−15** |
<!-- /changes -->

- Model, [`src/hscaffold/model/module/board/issue/`](../../../src/hscaffold/model/module/board/issue/enums.py): `IssueLabels` ([`label.py:19-150`](../../../src/hscaffold/model/module/board/issue/label/label.py#L19)), `FiledCustomerIssue` ([`filed.py:20`](../../../src/hscaffold/model/module/board/issue/filed/filed.py#L20)), `IssueFormReport` with its `off` property ([`report.py:114`](../../../src/hscaffold/model/module/board/issue/report/report.py#L114)), their enums and exceptions.
- Module, [`src/hscaffold/module/board/issue/`](../../../src/hscaffold/module/board/issue/form/form.py): the form render, the filing, the approval and the `SEIssueError` family ([`issue_errors.py:11`](../../../src/hscaffold/module/board/issue/exception/issue_errors.py#L11)).
- Adapter guard, [`src/hscaffold/extension/adapter/git/label/label.py`](../../../src/hscaffold/extension/adapter/git/label/label.py): a stand-alone guard that leaves `host.py` untouched.
- Wiring: [`file.py:297-312`](../../../src/hscaffold/module/setup/generation/step/file/file.py#L297), [`performer.py:150-162`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py#L150) and, in the review round, [`render.py:139-162`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L139).
- Templates and catalogue: the GitHub forms and the new [`config.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/config.yml) (blank issues off, security policy linked), the GitLab templates, and [`app.yaml:7988-7996`](../../../src/hscaffold/conf/app.yaml#L7988).
- READMEs: [`board`](../../../src/hscaffold/module/board/README.md), [`model board`](../../../src/hscaffold/model/module/board/README.md), [`git adapter`](../../../src/hscaffold/extension/adapter/git/README.md), [`conf`](../../../src/hscaffold/conf/README.md), [`lifecycle`](../../../src/hscaffold/module/lifecycle/README.md) and [`setup`](../../../src/hscaffold/module/setup/README.md).
- Tests under [`tests/module/board/issue/`](../../../tests/module/board/issue/filing/test_filing.py), [`tests/model/module/board/issue/`](../../../tests/model/module/board/issue/label/test_label.py), [`tests/extension/adapter/git/label/`](../../../tests/extension/adapter/git/label/test_label.py), plus the setup and upgrade tests ([`test_pipeline.py:83`](../../../tests/module/lifecycle/upgrade/render/test_pipeline.py#L83)).

## 🧪 How to test it

```bash
uv run pytest tests/module/board/issue tests/model/module/board/issue tests/extension/adapter/git/label -n 2
uv run pytest tests/module/lifecycle/upgrade/render tests/module/setup/generation/step -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 29988 passed on the changes merged onto develop.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt): clean.
- [Verdict](tests-evidences/verdict.json) and [onto develop](tests-evidences/onto-develop.txt): `checks.py` passed.
- [Planner facts](tests-evidences/planner-facts.md), [plan view](tests-evidences/plan-view.txt), [ticket refs](tests-evidences/ticket-refs.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): the planning checks.

## 🧐 Assumptions accepted

- The Proposed keys and values of UC-F6-07 (`board.approval-label`, `board.issue-labels`, `board.issue-forms`) are followed: the most conservative option.
- GitHub gets YAML forms and a configuration, GitLab gets Markdown templates, and a host that offers less is reported as a degradation (REQ-T03-04).
- Bitbucket renders what it offers and reports the rest as a degradation a test can read.
- The approval label's colour and description are the ticket's choice: the specifications leave them open.
- A board failure is reported and `board sync` is not built: no ticket is given this work.
- In the review round: the issue forms follow the pipeline gate on upgrade (D15, REQ-T07-02).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/extension/adapter/pm/tool.py`](../../../src/hscaffold/extension/adapter/pm/tool.py), [`label.py`](../../../src/hscaffold/extension/adapter/git/label/label.py), [`approval.py`](../../../src/hscaffold/module/board/issue/approval/approval.py) | `ApprovalLabelGuard` runs only inside `IssueApproval.remove`. `remove_label` can still remove the label with no caller check. Move the guard into the adapters' own call path in a later ticket. |
| [`github.py:94`](../../../src/hscaffold/extension/adapter/git/github/github.py#L94), [`uc-f6-07-report-a-customer-issue.md`](../../../docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) | The use case names `bug.yml` and `feature.yml`, the adapter writes `bug-report.yml` and `feature-request.yml`. Align one of them. |
| [`bug-report.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/bug-report.yml), [`feature-request.yml`](../../../src/hscaffold/conf/templates/adapter/git/github/form/feature-request.yml), [`bug.md`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/bug.md), [`feature.md`](../../../src/hscaffold/conf/templates/adapter/git/gitlab/issue/feature.md) | `_values` passes `bug-label` and `feature-label` but the templates hard-code the names. Use the placeholders. |
| [`form.py`](../../../src/hscaffold/module/board/issue/form/form.py), [`performer.py`](../../../src/hscaffold/module/setup/generation/step/performer/performer.py) | With no `git.repository`, `config.yml` is skipped and the person only sees a WARNING log. Surface the skipped reason in the init summary or doctor. |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | It names `conf/templates/adapter/git/<host>/issue/`, but GitHub's are in `form/`. Name both. |
| [`form.py`](../../../src/hscaffold/module/board/issue/form/form.py), [`test_gitlab.py`](../../../tests/module/board/issue/form/form/test_gitlab.py) | `IssueFormReport.degradation` is `None` for GitLab, though the adapter logs a degradation. Let the adapter return it with the files. |
| [`app.yaml`](../../../src/hscaffold/conf/app.yaml), [`label.py`](../../../src/hscaffold/model/module/board/issue/label/label.py) | The use-case keys are an engine catalogue section `board-issue`, and `issue-forms` is always on. Record it, or move the keys to `harness.yaml` when the use case is confirmed. |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Line 73 says the `upgrade` refresh 'is built with T6.08'. This ticket builds it. |
| [`test_pipeline.py`](../../../tests/module/lifecycle/upgrade/render/test_pipeline.py) | Add an `UpgradeDiff`-level test that no form is `removed`, a GitLab case, and a host change from GitHub to GitLab or plain. |
| [`render.py`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py) | The first upgrade of a project with a pipeline from before T6.07 adds the forms. Recorded in [IMPLEMENTATION.md](IMPLEMENTATION.md#d1); gate on their own manifest entry if unwanted. |
