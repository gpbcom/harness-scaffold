# 🎫 T7.10: Screen specifications drawn from the code and the screenshots

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The `adopt` flow now has a draw stage that writes one screen specification page per screen found in an existing graphical application.
- Every statement of a page is marked "(Proposed)" and cites a line of code or a screenshot, and the engine, not the agent, checks it before anything is written.
- Without an AI coding tool, a skeleton page is written from the screen inventory alone and the person is told that an agent is needed for the rest.
- A second run on the same inputs changes no file, and a page already drawn is never overwritten: a new draft becomes a proposal outside the specifications.
- Each screen's coverage row names its page, and the run reports pages written, pages refused and statements waiting for confirmation.

## 🏗️ How it works

1. **The stage:** `AdoptStage.DRAW` sits between the capture and importer stages, in [`src/hscaffold/model/module/adoption/step/enums.py:42`](../../../src/hscaffold/model/module/adoption/step/enums.py#L42).
2. **The step:** `AdoptDrawStep` builds a `ScreenDrawing` for the project root and keeps its exit code and results, in [`src/hscaffold/module/adoption/draw/step/step.py:55-65`](../../../src/hscaffold/module/adoption/draw/step/step.py#L55-L65).
3. **Inputs:** `draw_screens` reads the configuration, stops with success when no graphical interface is declared, then reads the inventory and the screenshot manifest. A missing input prints the step to run first and returns the usage code, in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:323-335`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L323-L335) and [`src/hscaffold/module/adoption/screen/spec/source/source.py:89-130`](../../../src/hscaffold/module/adoption/screen/spec/source/source.py#L89-L130).
4. **Owners and folders:** each interface's `screens-owner` gives the owner of its pages, and every owner's screens folder is checked before any agent runs, in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:336-340`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L336-L340).
5. **The tool:** `DrawingAgent.drawing_tool` picks the adapter given, else the first AI coding tool of project scope, else none, in [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:123-140`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L123-L140).
6. **Skip what did not change:** for each screen, a SHA-256 of its code file, screenshots and the template is compared with the record. The same digest, the same kind of page and an existing page give the outcome "unchanged", in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:349-366`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L349-L366). The digest is computed in [`src/hscaffold/module/adoption/screen/spec/record/record.py:109-139`](../../../src/hscaffold/module/adoption/screen/spec/record/record.py#L109-L139).
7. **The brief:** `DrawingBrief` fills the template with the route, the interface, the file and screenshot names, the states and the page template. It names files and never copies their contents, in [`src/hscaffold/module/adoption/screen/spec/brief/brief.py:49-80`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L49-L80) and [`src/hscaffold/conf/templates/adoption/screen/brief.md:23-32`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md#L23-L32).
8. **The agent run:** the request keeps only the read-only tools. The project's files are recorded before and after the run, and any difference refuses the whole drawing, even when the run itself failed, in [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:157-185`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L157-L185).
9. **The engine's check:** `DraftCheck` refuses sections that are missing, out of order, blank or extra, statements with no mark, no source or a source that does not exist, and states the screen was not found in, in [`src/hscaffold/module/adoption/screen/spec/check/check.py:225-242`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py#L225-L242). `DrawnPage` decides what a statement is, in [`src/hscaffold/module/adoption/screen/spec/page/page.py:216-240`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L216-L240).
10. **One retry:** a draft with findings is asked again once, with the refused lines added to the brief, in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:277-291`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L277-L291).
11. **Skeleton:** without a tool, `DrawnPage.skeleton_body` fills every section from the inventory, and the same check runs on it, in [`src/hscaffold/module/adoption/screen/spec/page/page.py:294-324`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L294-L324).
12. **Writing, only after all screens are drawn:** coverage rows first, then for each screen the page (or its proposal), the Covered by cell and last the record entry, in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:188-245`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L188-L245). The cell is filled by [`src/hscaffold/module/spec/coverage/file/file.py:332-368`](../../../src/hscaffold/module/spec/coverage/file/file.py#L332-L368).
13. **Report and exit code:** one line per screen, the counts and, without a tool, the need for one, in [`src/hscaffold/module/adoption/screen/spec/report/report.py:110-126`](../../../src/hscaffold/module/adoption/screen/spec/report/report.py#L110-L126). Any refused page gives the failure code, in [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:394-396`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L394-L396).

```mermaid
sequenceDiagram
  participant S as AdoptDrawStep
  participant D as ScreenDrawing
  participant A as DrawingAgent
  participant C as DraftCheck
  S->>D: draw_screens()
  loop each screen with an owner and changed inputs
    D->>A: draw(brief)
    A-->>D: page sections
    D->>C: problems(body)
    C-->>D: findings
  end
  D->>D: write coverage, pages, record
  D-->>S: exit code
```

### The test helper fixed on the way (K20)

The full suite of this ticket failed on a test of the screenshot capture (T7.09), the cancelled run of [`tests/module/adoption/capture/step/step/test_cleanup.py:53-60`](../../../tests/module/adoption/capture/step/step/test_cleanup.py#L53-L60). The cause was in the helper `watched_processes()`, at [`tests/module/adoption/capture/step/step/helpers.py:231-259`](../../../tests/module/adoption/capture/step/step/helpers.py#L231-L259), which samples the child processes every 10 ms and overwrote each description at every sample. A process that is exiting can still give its name while `cmdline()` returns an empty list, so the last sample could drop the server's port, which [`tests/module/adoption/capture/step/step/test_cleanup.py:35`](../../../tests/module/adoption/capture/step/step/test_cleanup.py#L35) looks for. Each pid now keeps every distinct command line seen, joined into one description, at [`tests/module/adoption/capture/step/step/helpers.py:238-248`](../../../tests/module/adoption/capture/step/step/helpers.py#L238-L248). The return type is unchanged, and no assertion changed.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [265](../../../src/hscaffold/conf/README.md#L265) | +1 | −0 |
| [`src/hscaffold/conf/templates/adoption/screen/brief.md`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md) | Added | [1-66](../../../src/hscaffold/conf/templates/adoption/screen/brief.md#L1) | +66 | −0 |
| [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) | Modified | [28-30](../../../src/hscaffold/model/module/adoption/README.md#L28), [71-75](../../../src/hscaffold/model/module/adoption/README.md#L71), [89](../../../src/hscaffold/model/module/adoption/README.md#L89), [96-97](../../../src/hscaffold/model/module/adoption/README.md#L96), [105](../../../src/hscaffold/model/module/adoption/README.md#L105), [337](../../../src/hscaffold/model/module/adoption/README.md#L337), [430-469](../../../src/hscaffold/model/module/adoption/README.md#L430), [542-552](../../../src/hscaffold/model/module/adoption/README.md#L542), [removed after 373](../../../src/hscaffold/model/module/adoption/README.md#L373) | +64 | −5 |
| [`src/hscaffold/model/module/adoption/screen/draft/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/screen/draft/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/enums.py`](../../../src/hscaffold/model/module/adoption/screen/draft/enums.py) | Added | [1-44](../../../src/hscaffold/model/module/adoption/screen/draft/enums.py#L1) | +44 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/finding/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/finding/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/screen/draft/finding/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/finding/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/finding/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/screen/draft/finding/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/finding/exception/draft_finding_exceptions.py`](../../../src/hscaffold/model/module/adoption/screen/draft/finding/exception/draft_finding_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/screen/draft/finding/exception/draft_finding_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/finding/finding.py`](../../../src/hscaffold/model/module/adoption/screen/draft/finding/finding.py) | Added | [1-94](../../../src/hscaffold/model/module/adoption/screen/draft/finding/finding.py#L1) | +94 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/screen/draft/record/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/entry/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py) | Added | [1-144](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py#L1) | +144 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/draft_entry_exceptions.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/draft_entry_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/exception/draft_entry_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/adoption/screen/draft/record/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/exception/draft_record_exceptions.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/exception/draft_record_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/adoption/screen/draft/record/exception/draft_record_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/record/record.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/record.py) | Added | [1-130](../../../src/hscaffold/model/module/adoption/screen/draft/record/record.py#L1) | +130 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/result/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/result/__init__.py) | Added | [1](../../../src/hscaffold/model/module/adoption/screen/draft/result/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/result/exception/__init__.py`](../../../src/hscaffold/model/module/adoption/screen/draft/result/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/adoption/screen/draft/result/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/result/exception/draft_result_exceptions.py`](../../../src/hscaffold/model/module/adoption/screen/draft/result/exception/draft_result_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/adoption/screen/draft/result/exception/draft_result_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/adoption/screen/draft/result/result.py`](../../../src/hscaffold/model/module/adoption/screen/draft/result/result.py) | Added | [1-164](../../../src/hscaffold/model/module/adoption/screen/draft/result/result.py#L1) | +164 | −0 |
| [`src/hscaffold/model/module/adoption/step/enums.py`](../../../src/hscaffold/model/module/adoption/step/enums.py) | Modified | [22](../../../src/hscaffold/model/module/adoption/step/enums.py#L22), [28](../../../src/hscaffold/model/module/adoption/step/enums.py#L28), [42](../../../src/hscaffold/model/module/adoption/step/enums.py#L42) | +3 | −0 |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md) | Modified | [7](../../../src/hscaffold/module/adoption/README.md#L7), [21-22](../../../src/hscaffold/module/adoption/README.md#L21), [26-27](../../../src/hscaffold/module/adoption/README.md#L26), [77](../../../src/hscaffold/module/adoption/README.md#L77), [130](../../../src/hscaffold/module/adoption/README.md#L130), [163](../../../src/hscaffold/module/adoption/README.md#L163), [232-233](../../../src/hscaffold/module/adoption/README.md#L232), [346-430](../../../src/hscaffold/module/adoption/README.md#L346), [517](../../../src/hscaffold/module/adoption/README.md#L517), [658-659](../../../src/hscaffold/module/adoption/README.md#L658), [717-736](../../../src/hscaffold/module/adoption/README.md#L717), [779-784](../../../src/hscaffold/module/adoption/README.md#L779) | +124 | −7 |
| [`src/hscaffold/module/adoption/draw/__init__.py`](../../../src/hscaffold/module/adoption/draw/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/draw/step/__init__.py`](../../../src/hscaffold/module/adoption/draw/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/draw/step/step.py`](../../../src/hscaffold/module/adoption/draw/step/step.py) | Added | [1-65](../../../src/hscaffold/module/adoption/draw/step/step.py#L1) | +65 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/agent/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/agent/agent.py`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py) | Added | [1-185](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L1) | +185 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/brief/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/brief/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/brief/brief.py`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py) | Added | [1-94](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L1) | +94 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/check/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/check/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/check/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/check/check.py`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py) | Added | [1-242](../../../src/hscaffold/module/adoption/screen/spec/check/check.py#L1) | +242 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/drawing/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/drawing/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/drawing/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py) | Added | [1-396](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L1) | +396 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/exception/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/module/adoption/screen/spec/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py`](../../../src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py) | Added | [1-58](../../../src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py#L1) | +58 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/page/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/page/page.py`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py) | Added | [1-364](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L1) | +364 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/record/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/record/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/record/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/record/record.py`](../../../src/hscaffold/module/adoption/screen/spec/record/record.py) | Added | [1-139](../../../src/hscaffold/module/adoption/screen/spec/record/record.py#L1) | +139 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/report/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/report/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/report/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/report/report.py`](../../../src/hscaffold/module/adoption/screen/spec/report/report.py) | Added | [1-126](../../../src/hscaffold/module/adoption/screen/spec/report/report.py#L1) | +126 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/source/__init__.py`](../../../src/hscaffold/module/adoption/screen/spec/source/__init__.py) | Added | [1](../../../src/hscaffold/module/adoption/screen/spec/source/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/adoption/screen/spec/source/source.py`](../../../src/hscaffold/module/adoption/screen/spec/source/source.py) | Added | [1-142](../../../src/hscaffold/module/adoption/screen/spec/source/source.py#L1) | +142 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [1180-1187](../../../src/hscaffold/module/spec/README.md#L1180) | +8 | −0 |
| [`src/hscaffold/module/spec/coverage/file/file.py`](../../../src/hscaffold/module/spec/coverage/file/file.py) | Modified | [331-368](../../../src/hscaffold/module/spec/coverage/file/file.py#L331) | +38 | −0 |
| [`tests/model/module/adoption/screen/draft/finding/test_finding.py`](../../../tests/model/module/adoption/screen/draft/finding/test_finding.py) | Added | [1-90](../../../tests/model/module/adoption/screen/draft/finding/test_finding.py#L1) | +90 | −0 |
| [`tests/model/module/adoption/screen/draft/record/entry/test_entry.py`](../../../tests/model/module/adoption/screen/draft/record/entry/test_entry.py) | Added | [1-130](../../../tests/model/module/adoption/screen/draft/record/entry/test_entry.py#L1) | +130 | −0 |
| [`tests/model/module/adoption/screen/draft/record/test_record.py`](../../../tests/model/module/adoption/screen/draft/record/test_record.py) | Added | [1-118](../../../tests/model/module/adoption/screen/draft/record/test_record.py#L1) | +118 | −0 |
| [`tests/model/module/adoption/screen/draft/result/test_result.py`](../../../tests/model/module/adoption/screen/draft/result/test_result.py) | Added | [1-127](../../../tests/model/module/adoption/screen/draft/result/test_result.py#L1) | +127 | −0 |
| [`tests/model/module/adoption/screen/draft/test_enums.py`](../../../tests/model/module/adoption/screen/draft/test_enums.py) | Added | [1-48](../../../tests/model/module/adoption/screen/draft/test_enums.py#L1) | +48 | −0 |
| [`tests/model/module/adoption/step/test_enums.py`](../../../tests/model/module/adoption/step/test_enums.py) | Modified | [20](../../../tests/model/module/adoption/step/test_enums.py#L20), [37-47](../../../tests/model/module/adoption/step/test_enums.py#L37) | +12 | −0 |
| [`tests/module/adoption/capture/step/step/helpers.py`](../../../tests/module/adoption/capture/step/step/helpers.py) | Modified | [238](../../../tests/module/adoption/capture/step/step/helpers.py#L238), [244-248](../../../tests/module/adoption/capture/step/step/helpers.py#L244) | +6 | −1 |
| [`tests/module/adoption/draw/step/test_step.py`](../../../tests/module/adoption/draw/step/test_step.py) | Added | [1-44](../../../tests/module/adoption/draw/step/test_step.py#L1) | +44 | −0 |
| [`tests/module/adoption/screen/spec/agent/stand_in_tool.py`](../../../tests/module/adoption/screen/spec/agent/stand_in_tool.py) | Added | [1-55](../../../tests/module/adoption/screen/spec/agent/stand_in_tool.py#L1) | +55 | −0 |
| [`tests/module/adoption/screen/spec/agent/test_agent.py`](../../../tests/module/adoption/screen/spec/agent/test_agent.py) | Added | [1-174](../../../tests/module/adoption/screen/spec/agent/test_agent.py#L1) | +174 | −0 |
| [`tests/module/adoption/screen/spec/brief/test_brief.py`](../../../tests/module/adoption/screen/spec/brief/test_brief.py) | Added | [1-99](../../../tests/module/adoption/screen/spec/brief/test_brief.py#L1) | +99 | −0 |
| [`tests/module/adoption/screen/spec/check/test_check.py`](../../../tests/module/adoption/screen/spec/check/test_check.py) | Added | [1-182](../../../tests/module/adoption/screen/spec/check/test_check.py#L1) | +182 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/conftest.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/conftest.py) | Added | [1-15](../../../tests/module/adoption/screen/spec/drawing/drawing/conftest.py#L1) | +15 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/helpers.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py) | Added | [1-204](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py#L1) | +204 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/test_again.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_again.py) | Added | [1-66](../../../tests/module/adoption/screen/spec/drawing/drawing/test_again.py#L1) | +66 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py) | Added | [1-76](../../../tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py#L1) | +76 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py) | Added | [1-96](../../../tests/module/adoption/screen/spec/drawing/drawing/test_refusal.py#L1) | +96 | −0 |
| [`tests/module/adoption/screen/spec/drawing/drawing/test_skeleton.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_skeleton.py) | Added | [1-57](../../../tests/module/adoption/screen/spec/drawing/drawing/test_skeleton.py#L1) | +57 | −0 |
| [`tests/module/adoption/screen/spec/drawing/stand_in_tool.py`](../../../tests/module/adoption/screen/spec/drawing/stand_in_tool.py) | Added | [1-70](../../../tests/module/adoption/screen/spec/drawing/stand_in_tool.py#L1) | +70 | −0 |
| [`tests/module/adoption/screen/spec/exception/test_drawing_errors.py`](../../../tests/module/adoption/screen/spec/exception/test_drawing_errors.py) | Added | [1-58](../../../tests/module/adoption/screen/spec/exception/test_drawing_errors.py#L1) | +58 | −0 |
| [`tests/module/adoption/screen/spec/page/test_page.py`](../../../tests/module/adoption/screen/spec/page/test_page.py) | Added | [1-206](../../../tests/module/adoption/screen/spec/page/test_page.py#L1) | +206 | −0 |
| [`tests/module/adoption/screen/spec/record/test_record.py`](../../../tests/module/adoption/screen/spec/record/test_record.py) | Added | [1-115](../../../tests/module/adoption/screen/spec/record/test_record.py#L1) | +115 | −0 |
| [`tests/module/adoption/screen/spec/report/test_report.py`](../../../tests/module/adoption/screen/spec/report/test_report.py) | Added | [1-99](../../../tests/module/adoption/screen/spec/report/test_report.py#L1) | +99 | −0 |
| [`tests/module/adoption/screen/spec/source/test_source.py`](../../../tests/module/adoption/screen/spec/source/test_source.py) | Added | [1-134](../../../tests/module/adoption/screen/spec/source/test_source.py#L1) | +134 | −0 |
| [`tests/module/spec/coverage/file/test_file.py`](../../../tests/module/spec/coverage/file/test_file.py) | Modified | [26-31](../../../tests/module/spec/coverage/file/test_file.py#L26), [184-262](../../../tests/module/spec/coverage/file/test_file.py#L184) | +85 | −0 |
| **72 files** | | | **+5251** | **−13** |
<!-- /changes -->

- [`src/hscaffold/conf/templates/adoption/screen/brief.md`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md): the brief of the drawing agent, with its marks, sources and answer format ([`lines 45-61`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md#L45-L61)).
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): a table row for the new template folder ([`line 265`](../../../src/hscaffold/conf/README.md#L265)).
- [`src/hscaffold/model/module/adoption/screen/draft/enums.py`](../../../src/hscaffold/model/module/adoption/screen/draft/enums.py): `DraftCause` and `DraftOutcome`.
- [`src/hscaffold/model/module/adoption/screen/draft/result/result.py`](../../../src/hscaffold/model/module/adoption/screen/draft/result/result.py) and [`src/hscaffold/model/module/adoption/screen/draft/finding/finding.py`](../../../src/hscaffold/model/module/adoption/screen/draft/finding/finding.py): the outcome of one screen and one refused statement, with their exceptions.
- [`src/hscaffold/model/module/adoption/screen/draft/record/record.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/record.py) and [`src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py): the record of the drawing, one entry per interface and route.
- [`src/hscaffold/model/module/adoption/step/enums.py`](../../../src/hscaffold/model/module/adoption/step/enums.py): the `DRAW` stage.
- [`src/hscaffold/module/adoption/draw/step/step.py`](../../../src/hscaffold/module/adoption/draw/step/step.py): the thin step of the flow.
- [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py): the orchestration, described above.
- [`src/hscaffold/module/adoption/screen/spec/agent/agent.py`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py): the read-only agent run and the refusal of writes.
- [`src/hscaffold/module/adoption/screen/spec/page/page.py`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py) and [`src/hscaffold/module/adoption/screen/spec/check/check.py`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py): the statement syntax and the engine's check.
- [`src/hscaffold/module/adoption/screen/spec/source/source.py`](../../../src/hscaffold/module/adoption/screen/spec/source/source.py) and [`src/hscaffold/module/adoption/screen/spec/record/record.py`](../../../src/hscaffold/module/adoption/screen/spec/record/record.py): the inputs read and the record file.
- [`src/hscaffold/module/adoption/screen/spec/brief/brief.py`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py), [`src/hscaffold/module/adoption/screen/spec/report/report.py`](../../../src/hscaffold/module/adoption/screen/spec/report/report.py) and [`src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py`](../../../src/hscaffold/module/adoption/screen/spec/exception/drawing_errors.py): the brief, the report and the drawing errors.
- [`src/hscaffold/module/spec/coverage/file/file.py`](../../../src/hscaffold/module/spec/coverage/file/file.py): the new `cover` method ([`lines 332-368`](../../../src/hscaffold/module/spec/coverage/file/file.py#L332-L368)).
- [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md), [`src/hscaffold/model/module/adoption/README.md`](../../../src/hscaffold/model/module/adoption/README.md) and [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md): the draw step, the draft models and the cover of a row.
- [`tests/module/adoption/capture/step/step/helpers.py`](../../../tests/module/adoption/capture/step/step/helpers.py): the K20 fix of the process watcher ([`lines 238-248`](../../../tests/module/adoption/capture/step/step/helpers.py#L238-L248)), described above.
- Tests under [`tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py) and its neighbours: the acceptance cases on a sample application, plus unit tests of each class and model listed in the table.

## 🧪 How to test it

```bash
uv run pytest tests/module/adoption/screen/spec -n 2
uv run pytest tests/module/adoption/draw tests/model/module/adoption tests/module/spec/coverage -n 2
uv run pytest tests/convention -n 2
uv run pytest tests/module/adoption/capture/step/step -n 2
```

The first runs the drawing, its check and its agent with stand-in tools. The second runs the step, the models and `cover`. The third runs the convention rules. The fourth runs the capture tests that use the fixed process watcher.

## 🧾 Evidence

- [Verdict of all checks](tests-evidences/verdict.json): passed.
- [Tests](tests-evidences/pytest.txt): 37558 passed, 58 skipped, 1 warning.
- [Types](tests-evidences/mypy.txt): no issue in 5802 source files.
- [Lint](tests-evidences/ruff-check.txt): passed.
- [Format](tests-evidences/ruff-format.txt): 66 files already formatted.
- [On top of develop](tests-evidences/onto-develop.txt): checked on a shared branch commit that holds `origin/develop`.
- [Folder limits with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.

## 🧐 Assumptions accepted

- K20: the full test suite was not run by the worker. Accepted: `checks.py` ran it afterwards. [`docs/tickets/T7.10/tests-evidences/pytest.txt`](tests-evidences/pytest.txt) was written at 12:04, after the change to [`tests/module/adoption/capture/step/step/helpers.py`](../../../tests/module/adoption/capture/step/step/helpers.py) at 11:48, and gives 37558 passed, 58 skipped, with [`tests/module/adoption/capture/step/step/test_cleanup.py`](../../../tests/module/adoption/capture/step/step/test_cleanup.py) included. [`docs/tickets/T7.10/tests-evidences/verdict.json`](tests-evidences/verdict.json) reports passed.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): a read-only agent whose answer the engine checks and writes. Accepted as the stricter reading of the roadmap and UC-F10-08.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): no command, the drawing is the DRAW step of `adopt`. Accepted, because `hscaffold spec gui draw` is only Proposed.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): a page already drawn is never changed, and a new draft becomes a proposal. Accepted (UC-F10-08, Proposed). The proposals sit in the retro-specs folder, which keeps the P3 ID check green.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): only AI tools of project scope draw screens, with a skeleton otherwise. Accepted as the narrower choice.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): an interface with no `screens-owner` gets no page and is reported as unowned. Accepted, because the specifications say nothing about where such a page goes.
- [`docs/tickets/T7.10/TICKET.md`](TICKET.md): one retry, no list of rejected statements, no cost limit, and confirmation means removing the mark. Accepted, because these are Proposed or not asked for by the roadmap row.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T7.10/EXPLAIN.md`](EXPLAIN.md), [`docs/tickets/T7.10/IMPLEMENTATION.md`](IMPLEMENTATION.md) | Owner: the explainer, after K20. Explain the fix to `watched_processes()` in [`tests/module/adoption/capture/step/step/helpers.py`](../../../tests/module/adoption/capture/step/step/helpers.py), and in IMPLEMENTATION say it was chosen over waiting for the process or retrying the assertion. Done in this version of both documents. |
| [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py), [`tests/module/adoption/screen/spec/drawing/drawing/test_again.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_again.py) | Owner: K13. A skeleton page drawn without an AI tool is never replaced once an agent is configured. The entry's skeleton flag differs, so the screen is drawn again, but `_write` sends the result to `screen-proposals/` because the page exists. Consider replacing a skeleton page that nobody has edited, and test that case. |
| [`src/hscaffold/module/adoption/screen/spec/source/source.py`](../../../src/hscaffold/module/adoption/screen/spec/source/source.py), [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py), [`tests/module/adoption/screen/spec/drawing/drawing/test_again.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_again.py) | Owner: K13. Carried over from round 2. Refuse, or warn about, a `specs.retro.folder` set inside the specifications folder. A proposal written there would hold a second copy of the page's ID and make the P3 check fail. Test that case. |
| [`tests/module/adoption/screen/spec/page/test_page.py`](../../../tests/module/adoption/screen/spec/page/test_page.py), [`tests/module/adoption/screen/spec/report/test_report.py`](../../../tests/module/adoption/screen/spec/report/test_report.py) | Owner: K07. Carried over from round 2. Add unit tests for `DrawnPage.proposal_of(page, folder)` with a folder and without one, and for the proposal line of `DrawingReport.result_line`. |
| [`src/hscaffold/module/adoption/README.md`](../../../src/hscaffold/module/adoption/README.md), [`src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py`](../../../src/hscaffold/model/module/adoption/screen/draft/record/entry/entry.py) | Owner: K18. Step 9 of the README says the Covered by cell gets "the mark (Proposed)". The cell holds the bare ID, and the mark is in the Item cell. In the Mermaid diagram, the "findings" arrow and the "findings after the retry" arrow both leave check, so the retry looks like a loop with no end. `DraftEntry.digest` is documented as the digest of the page, but it is the digest of the sources and the template. Fix the wording. |
| [`tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py`](../../../tests/module/adoption/screen/spec/drawing/drawing/test_drawn.py) | Owner: K07. AC 9 rests on one Linux test, `test_no_written_file_holds_a_backslash`. Once CI has a Windows and a macOS job, run this folder there to show that the pages are identical in structure across the three systems. |
