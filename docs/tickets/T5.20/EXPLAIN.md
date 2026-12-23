# 🎫 T5.20: Agent kinds routed to several AI coding tools

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can send each agent kind to one of its AI coding tools through `orchestrator.routing`; a kind it does not name runs on the first tool of `ai-tools`.
- A routing to a tool that `ai-tools` does not list is refused when the configuration is loaded, with the tools that are listed.
- A ticket run refuses a routed tool that is not installed or has no headless mode before it makes any worktree, naming the kind and the tool.
- The run journal records the tool each task last started on.
- A workflow pack run can record the tool of each agent step without changing the pack or its controls.

## 🏗️ How it works

1. **Load the configuration:** the models check the shape of the routing (each agent kind to a kebab-case name), in [`src/hscaffold/model/core/config/orchestrator/config.py:222`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L222).
2. **Check the routed tools exist:** after the models, the file class refuses a tool that is not an id of `ai-tools`, in [`src/hscaffold/core/config/file.py:413`](../../../src/hscaffold/core/config/file.py#L413), which calls [`src/hscaffold/core/config/file.py:286`](../../../src/hscaffold/core/config/file.py#L286).
3. **Build the routing:** a ticket run given neither a routing nor an adapter builds one from the configuration, and passes the default tool's adapter to the gate, in [`src/hscaffold/module/ticket/run/run.py:186`](../../../src/hscaffold/module/ticket/run/run.py#L186).
4. **Check the tools are usable:** after the gate and before the journal or any worktree, each distinct routed tool of the plan's kinds, the integrator and the reviewer is checked, in [`src/hscaffold/module/ticket/run/run.py:196`](../../../src/hscaffold/module/ticket/run/run.py#L196). The check itself is [`src/hscaffold/engine/orchestrator/routing/routing.py:192`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L192).
5. **Name the tool of a kind:** the routed tool, else the first tool, in [`src/hscaffold/engine/orchestrator/routing/routing.py:120`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L120). The adapters are loaded on first use, and a tool with no adapter is refused, in [`src/hscaffold/engine/orchestrator/routing/routing.py:58`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L58).
6. **Start each worker on its tool:** the wave resolves the task's kind and adapter, then records the start with the tool, in [`src/hscaffold/module/ticket/run/wave/wave.py:268`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L268).
7. **Keep the tool in the journal:** the recorder writes `tool` only when there is one, and keeps it through the end and the integration of the task, in [`src/hscaffold/engine/orchestrator/run/journal/journal.py:557`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L557). The model checks its shape in [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py:201`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L201).
8. **Start the other agents on their tools:** the integrator and the reviewer in [`src/hscaffold/module/ticket/run/run.py:240`](../../../src/hscaffold/module/ticket/run/run.py#L240) and [`src/hscaffold/module/ticket/run/run.py:274`](../../../src/hscaffold/module/ticket/run/run.py#L274), each fixer in [`src/hscaffold/module/ticket/review/fix/fix.py:131`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L131).
9. **Route a workflow pack:** `RoutedStepPerformer` resolves the adapter of an agent step, records its tool by step name, then hands the unchanged step to the inner performer, in [`src/hscaffold/engine/orchestrator/routing/performer/performer.py:45`](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py#L45).
10. **Name the provider of a kind:** the adapter's catalogue provider, else its id, for the credit check's caller, in [`src/hscaffold/engine/orchestrator/routing/routing.py:175`](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L175). Nothing in the ticket run calls it yet.

```mermaid
sequenceDiagram
  participant R as TicketRun
  participant A as AgentRouting
  participant W as TicketWave
  participant J as JournalRecorder
  R->>A: build from the configuration
  R->>A: check_available(kinds)
  A-->>R: every routed tool is usable
  R->>W: run the waves with the routing
  W->>A: tool_for and adapter_for the task's kind
  W->>J: task_started(task, tool)
  R->>A: adapter_for integrator, reviewer and fixers
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md) | Modified | [67-71](../../../src/hscaffold/core/config/README.md#L67), [108-110](../../../src/hscaffold/core/config/README.md#L108), [132-144](../../../src/hscaffold/core/config/README.md#L132), [198](../../../src/hscaffold/core/config/README.md#L198), [207](../../../src/hscaffold/core/config/README.md#L207) | +23 | −3 |
| [`src/hscaffold/core/config/file.py`](../../../src/hscaffold/core/config/file.py) | Modified | [32](../../../src/hscaffold/core/config/file.py#L32), [286-310](../../../src/hscaffold/core/config/file.py#L286), [329](../../../src/hscaffold/core/config/file.py#L329), [400](../../../src/hscaffold/core/config/file.py#L400), [404](../../../src/hscaffold/core/config/file.py#L404), [413-414](../../../src/hscaffold/core/config/file.py#L413) | +31 | −1 |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [30-32](../../../src/hscaffold/engine/orchestrator/README.md#L30), [66](../../../src/hscaffold/engine/orchestrator/README.md#L66), [100-102](../../../src/hscaffold/engine/orchestrator/README.md#L100), [107-108](../../../src/hscaffold/engine/orchestrator/README.md#L107), [232-277](../../../src/hscaffold/engine/orchestrator/README.md#L232), [284-285](../../../src/hscaffold/engine/orchestrator/README.md#L284), [295-296](../../../src/hscaffold/engine/orchestrator/README.md#L295), [347](../../../src/hscaffold/engine/orchestrator/README.md#L347), [600-603](../../../src/hscaffold/engine/orchestrator/README.md#L600), [680-700](../../../src/hscaffold/engine/orchestrator/README.md#L680), [717](../../../src/hscaffold/engine/orchestrator/README.md#L717), [729-730](../../../src/hscaffold/engine/orchestrator/README.md#L729) | +88 | −3 |
| [`src/hscaffold/engine/orchestrator/routing/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/__init__.py) | Added | [1](../../../src/hscaffold/engine/orchestrator/routing/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/engine/orchestrator/routing/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/engine/orchestrator/routing/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py`](../../../src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py) | Added | [1-34](../../../src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py#L1) | +34 | −0 |
| [`src/hscaffold/engine/orchestrator/routing/performer/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/performer/__init__.py) | Added | [1](../../../src/hscaffold/engine/orchestrator/routing/performer/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/engine/orchestrator/routing/performer/performer.py`](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py) | Added | [1-65](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py#L1) | +65 | −0 |
| [`src/hscaffold/engine/orchestrator/routing/routing.py`](../../../src/hscaffold/engine/orchestrator/routing/routing.py) | Added | [1-221](../../../src/hscaffold/engine/orchestrator/routing/routing.py#L1) | +221 | −0 |
| [`src/hscaffold/engine/orchestrator/run/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py) | Modified | [233](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L233), [244](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L244), [259-260](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L259), [557](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L557), [562](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L562), [571](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L571), [579-580](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L579), [622](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L622), [656](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L656) | +11 | −2 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/README.md`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md) | Modified | [83](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L83), [98-99](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L98), [120-124](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L120), [127-130](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L127), [149](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L149), [171](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md#L171) | +14 | −2 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py) | Modified | [12](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py#L12), [26](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py#L26) | +2 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py) | Modified | [39-42](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py#L39) | +4 | −0 |
| [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py) | Modified | [5](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L5), [21](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L21), [33](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L33), [42](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L42), [47](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L47), [65](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L65), [200-221](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L200) | +28 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [30-31](../../../src/hscaffold/module/ticket/README.md#L30), [280](../../../src/hscaffold/module/ticket/README.md#L280), [284](../../../src/hscaffold/module/ticket/README.md#L284), [483-487](../../../src/hscaffold/module/ticket/README.md#L483), [496-502](../../../src/hscaffold/module/ticket/README.md#L496), [507-508](../../../src/hscaffold/module/ticket/README.md#L507), [715](../../../src/hscaffold/module/ticket/README.md#L715), [1067-1081](../../../src/hscaffold/module/ticket/README.md#L1067) | +34 | −7 |
| [`src/hscaffold/module/ticket/review/fix/fix.py`](../../../src/hscaffold/module/ticket/review/fix/fix.py) | Modified | [9](../../../src/hscaffold/module/ticket/review/fix/fix.py#L9), [13](../../../src/hscaffold/module/ticket/review/fix/fix.py#L13), [35-36](../../../src/hscaffold/module/ticket/review/fix/fix.py#L35), [42](../../../src/hscaffold/module/ticket/review/fix/fix.py#L42), [57](../../../src/hscaffold/module/ticket/review/fix/fix.py#L57), [70](../../../src/hscaffold/module/ticket/review/fix/fix.py#L70), [80](../../../src/hscaffold/module/ticket/review/fix/fix.py#L80), [119](../../../src/hscaffold/module/ticket/review/fix/fix.py#L119), [130-134](../../../src/hscaffold/module/ticket/review/fix/fix.py#L130), [136](../../../src/hscaffold/module/ticket/review/fix/fix.py#L136) | +15 | −2 |
| [`src/hscaffold/module/ticket/run/factory/factory.py`](../../../src/hscaffold/module/ticket/run/factory/factory.py) | Modified | [12](../../../src/hscaffold/module/ticket/run/factory/factory.py#L12), [28](../../../src/hscaffold/module/ticket/run/factory/factory.py#L28), [40](../../../src/hscaffold/module/ticket/run/factory/factory.py#L40), [52](../../../src/hscaffold/module/ticket/run/factory/factory.py#L52), [62](../../../src/hscaffold/module/ticket/run/factory/factory.py#L62), [76-78](../../../src/hscaffold/module/ticket/run/factory/factory.py#L76) | +8 | −1 |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | Modified | [16](../../../src/hscaffold/module/ticket/run/run.py#L16), [24](../../../src/hscaffold/module/ticket/run/run.py#L24), [53-54](../../../src/hscaffold/module/ticket/run/run.py#L53), [84](../../../src/hscaffold/module/ticket/run/run.py#L84), [96-97](../../../src/hscaffold/module/ticket/run/run.py#L96), [107](../../../src/hscaffold/module/ticket/run/run.py#L107), [151-168](../../../src/hscaffold/module/ticket/run/run.py#L151), [174](../../../src/hscaffold/module/ticket/run/run.py#L174), [181-182](../../../src/hscaffold/module/ticket/run/run.py#L181), [186-191](../../../src/hscaffold/module/ticket/run/run.py#L186), [196-199](../../../src/hscaffold/module/ticket/run/run.py#L196), [227](../../../src/hscaffold/module/ticket/run/run.py#L227), [240](../../../src/hscaffold/module/ticket/run/run.py#L240), [242](../../../src/hscaffold/module/ticket/run/run.py#L242), [254](../../../src/hscaffold/module/ticket/run/run.py#L254), [270-272](../../../src/hscaffold/module/ticket/run/run.py#L270), [274](../../../src/hscaffold/module/ticket/run/run.py#L274), [removed after 192](../../../src/hscaffold/module/ticket/run/run.py#L192) | +47 | −6 |
| [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py) | Modified | [11](../../../src/hscaffold/module/ticket/run/wave/wave.py#L11), [22](../../../src/hscaffold/module/ticket/run/wave/wave.py#L22), [51-52](../../../src/hscaffold/module/ticket/run/wave/wave.py#L51), [82](../../../src/hscaffold/module/ticket/run/wave/wave.py#L82), [97](../../../src/hscaffold/module/ticket/run/wave/wave.py#L97), [109](../../../src/hscaffold/module/ticket/run/wave/wave.py#L109), [259-261](../../../src/hscaffold/module/ticket/run/wave/wave.py#L259), [266-272](../../../src/hscaffold/module/ticket/run/wave/wave.py#L266), [274-275](../../../src/hscaffold/module/ticket/run/wave/wave.py#L274) | +19 | −2 |
| [`tests/core/config/test_routing_tool.py`](../../../tests/core/config/test_routing_tool.py) | Added | [1-102](../../../tests/core/config/test_routing_tool.py#L1) | +102 | −0 |
| [`tests/core/exception/test_catalog.py`](../../../tests/core/exception/test_catalog.py) | Modified | [49-50](../../../tests/core/exception/test_catalog.py#L49) | +2 | −0 |
| [`tests/engine/orchestrator/routing/conftest.py`](../../../tests/engine/orchestrator/routing/conftest.py) | Added | [1-47](../../../tests/engine/orchestrator/routing/conftest.py#L1) | +47 | −0 |
| [`tests/engine/orchestrator/routing/exception/test_routing_errors.py`](../../../tests/engine/orchestrator/routing/exception/test_routing_errors.py) | Added | [1-45](../../../tests/engine/orchestrator/routing/exception/test_routing_errors.py#L1) | +45 | −0 |
| [`tests/engine/orchestrator/routing/pack/stand_in_first.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_first.py) | Added | [1-40](../../../tests/engine/orchestrator/routing/pack/stand_in_first.py#L1) | +40 | −0 |
| [`tests/engine/orchestrator/routing/pack/stand_in_performer.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_performer.py) | Added | [1-26](../../../tests/engine/orchestrator/routing/pack/stand_in_performer.py#L1) | +26 | −0 |
| [`tests/engine/orchestrator/routing/pack/stand_in_second.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_second.py) | Added | [1-40](../../../tests/engine/orchestrator/routing/pack/stand_in_second.py#L1) | +40 | −0 |
| [`tests/engine/orchestrator/routing/pack/test_default.py`](../../../tests/engine/orchestrator/routing/pack/test_default.py) | Added | [1-83](../../../tests/engine/orchestrator/routing/pack/test_default.py#L1) | +83 | −0 |
| [`tests/engine/orchestrator/routing/performer/test_performer.py`](../../../tests/engine/orchestrator/routing/performer/test_performer.py) | Added | [1-101](../../../tests/engine/orchestrator/routing/performer/test_performer.py#L1) | +101 | −0 |
| [`tests/engine/orchestrator/routing/test_available.py`](../../../tests/engine/orchestrator/routing/test_available.py) | Added | [1-81](../../../tests/engine/orchestrator/routing/test_available.py#L1) | +81 | −0 |
| [`tests/engine/orchestrator/routing/test_credit.py`](../../../tests/engine/orchestrator/routing/test_credit.py) | Added | [1-53](../../../tests/engine/orchestrator/routing/test_credit.py#L1) | +53 | −0 |
| [`tests/engine/orchestrator/routing/test_routing.py`](../../../tests/engine/orchestrator/routing/test_routing.py) | Added | [1-134](../../../tests/engine/orchestrator/routing/test_routing.py#L1) | +134 | −0 |
| [`tests/engine/orchestrator/routing/tool/first.py`](../../../tests/engine/orchestrator/routing/tool/first.py) | Added | [1-45](../../../tests/engine/orchestrator/routing/tool/first.py#L1) | +45 | −0 |
| [`tests/engine/orchestrator/routing/tool/second.py`](../../../tests/engine/orchestrator/routing/tool/second.py) | Added | [1-19](../../../tests/engine/orchestrator/routing/tool/second.py#L1) | +19 | −0 |
| [`tests/engine/orchestrator/run/journal/test_tool.py`](../../../tests/engine/orchestrator/run/journal/test_tool.py) | Added | [1-127](../../../tests/engine/orchestrator/run/journal/test_tool.py#L1) | +127 | −0 |
| [`tests/model/engine/orchestrator/run/journal/task/test_tool.py`](../../../tests/model/engine/orchestrator/run/journal/task/test_tool.py) | Added | [1-68](../../../tests/model/engine/orchestrator/run/journal/task/test_tool.py#L1) | +68 | −0 |
| [`tests/module/ticket/review/fix/test_routing.py`](../../../tests/module/ticket/review/fix/test_routing.py) | Added | [1-67](../../../tests/module/ticket/review/fix/test_routing.py#L1) | +67 | −0 |
| [`tests/module/ticket/run/factory/test_routing.py`](../../../tests/module/ticket/run/factory/test_routing.py) | Added | [1-24](../../../tests/module/ticket/run/factory/test_routing.py#L1) | +24 | −0 |
| [`tests/module/ticket/run/run/test_routing.py`](../../../tests/module/ticket/run/run/test_routing.py) | Added | [1-86](../../../tests/module/ticket/run/run/test_routing.py#L1) | +86 | −0 |
| [`tests/module/ticket/run/tool/first.py`](../../../tests/module/ticket/run/tool/first.py) | Added | [1-64](../../../tests/module/ticket/run/tool/first.py#L1) | +64 | −0 |
| [`tests/module/ticket/run/tool/second.py`](../../../tests/module/ticket/run/tool/second.py) | Added | [1-46](../../../tests/module/ticket/run/tool/second.py#L1) | +46 | −0 |
| [`tests/module/ticket/run/wave/test_routing.py`](../../../tests/module/ticket/run/wave/test_routing.py) | Added | [1-95](../../../tests/module/ticket/run/wave/test_routing.py#L1) | +95 | −0 |
| **41 files** | | | **+2054** | **−29** |
<!-- /changes -->

- [`src/hscaffold/core/config/file.py`](../../../src/hscaffold/core/config/file.py), lines [`286-310`](../../../src/hscaffold/core/config/file.py#L286-L310) and [`413-414`](../../../src/hscaffold/core/config/file.py#L413-L414): the check of the routed tools against `ai-tools`, called once the models have accepted the data.
- [`src/hscaffold/engine/orchestrator/routing/routing.py`](../../../src/hscaffold/engine/orchestrator/routing/routing.py): the new `AgentRouting`, which gives the tool, adapter and provider of each kind and checks availability.
- [`src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py`](../../../src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py), [`src/hscaffold/engine/orchestrator/routing/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/exception/__init__.py): the error family, with the kind and tool kept on the unavailable error ([`15-34`](../../../src/hscaffold/engine/orchestrator/routing/exception/routing_errors.py#L15-L34)).
- [`src/hscaffold/engine/orchestrator/routing/performer/performer.py`](../../../src/hscaffold/engine/orchestrator/routing/performer/performer.py): the new pack performer that records each agent step's tool.
- [`src/hscaffold/engine/orchestrator/routing/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/__init__.py), [`src/hscaffold/engine/orchestrator/routing/performer/__init__.py`](../../../src/hscaffold/engine/orchestrator/routing/performer/__init__.py): the package docstrings.
- [`src/hscaffold/model/engine/orchestrator/run/journal/task/task.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py), lines [`200-221`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/task.py#L200-L221): the optional `tool` field and its validator, with `SEJournalTaskInvalidTool` in [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/journal_task_exceptions.py) and its export in [`src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/run/journal/task/exception/__init__.py).
- [`src/hscaffold/engine/orchestrator/run/journal/journal.py`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py), lines [`579-580`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L579-L580), [`622`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L622) and [`656`](../../../src/hscaffold/engine/orchestrator/run/journal/journal.py#L656): the tool is taken at the start and copied at the end and the integration.
- [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py), lines [`151-168`](../../../src/hscaffold/module/ticket/run/run.py#L151-L168) and [`186-199`](../../../src/hscaffold/module/ticket/run/run.py#L186-L199): the run builds the routing, checks it before `passed` is set and gives the integrator and reviewer their adapters.
- [`src/hscaffold/module/ticket/run/factory/factory.py`](../../../src/hscaffold/module/ticket/run/factory/factory.py), [`src/hscaffold/module/ticket/run/wave/wave.py`](../../../src/hscaffold/module/ticket/run/wave/wave.py), [`src/hscaffold/module/ticket/review/fix/fix.py`](../../../src/hscaffold/module/ticket/review/fix/fix.py): each takes an optional routing; the wave ([`266-275`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L266-L275)) and the fix round ([`130-136`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L130-L136)) start each agent on its kind's tool.
- [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md), [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md), [`src/hscaffold/model/engine/orchestrator/run/journal/README.md`](../../../src/hscaffold/model/engine/orchestrator/run/journal/README.md), [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md): they describe the routing, the refusal and the recorded tool (TKT-29).
- Tests of the routing package: [`tests/engine/orchestrator/routing/test_routing.py`](../../../tests/engine/orchestrator/routing/test_routing.py), [`tests/engine/orchestrator/routing/test_available.py`](../../../tests/engine/orchestrator/routing/test_available.py), [`tests/engine/orchestrator/routing/test_credit.py`](../../../tests/engine/orchestrator/routing/test_credit.py), [`tests/engine/orchestrator/routing/exception/test_routing_errors.py`](../../../tests/engine/orchestrator/routing/exception/test_routing_errors.py), [`tests/engine/orchestrator/routing/pack/test_default.py`](../../../tests/engine/orchestrator/routing/pack/test_default.py) and [`tests/engine/orchestrator/routing/performer/test_performer.py`](../../../tests/engine/orchestrator/routing/performer/test_performer.py), with their helpers [`tests/engine/orchestrator/routing/conftest.py`](../../../tests/engine/orchestrator/routing/conftest.py), [`tests/engine/orchestrator/routing/tool/first.py`](../../../tests/engine/orchestrator/routing/tool/first.py), [`tests/engine/orchestrator/routing/tool/second.py`](../../../tests/engine/orchestrator/routing/tool/second.py), [`tests/engine/orchestrator/routing/pack/stand_in_first.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_first.py), [`tests/engine/orchestrator/routing/pack/stand_in_second.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_second.py) and [`tests/engine/orchestrator/routing/pack/stand_in_performer.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_performer.py).
- Tests of the configuration and journal: [`tests/core/config/test_routing_tool.py`](../../../tests/core/config/test_routing_tool.py), [`tests/engine/orchestrator/run/journal/test_tool.py`](../../../tests/engine/orchestrator/run/journal/test_tool.py), [`tests/model/engine/orchestrator/run/journal/task/test_tool.py`](../../../tests/model/engine/orchestrator/run/journal/task/test_tool.py).
- [`tests/core/exception/test_catalog.py`](../../../tests/core/exception/test_catalog.py), lines [`49-50`](../../../tests/core/exception/test_catalog.py#L49-L50): builds errors that take a kind and a tool.
- Tests of the ticket run: [`tests/module/ticket/run/run/test_routing.py`](../../../tests/module/ticket/run/run/test_routing.py), [`tests/module/ticket/run/wave/test_routing.py`](../../../tests/module/ticket/run/wave/test_routing.py), [`tests/module/ticket/run/factory/test_routing.py`](../../../tests/module/ticket/run/factory/test_routing.py), [`tests/module/ticket/review/fix/test_routing.py`](../../../tests/module/ticket/review/fix/test_routing.py), with the stand-ins [`tests/module/ticket/run/tool/first.py`](../../../tests/module/ticket/run/tool/first.py) and [`tests/module/ticket/run/tool/second.py`](../../../tests/module/ticket/run/tool/second.py).

## 🧪 How to test it

The routing package, the configuration check and the journal:

```bash
uv run pytest tests/engine/orchestrator/routing tests/core/config/test_routing_tool.py tests/engine/orchestrator/run/journal/test_tool.py tests/model/engine/orchestrator/run/journal/task/test_tool.py -n 2
```

The ticket run routed across two stand-in tools:

```bash
uv run pytest tests/module/ticket/run/run/test_routing.py tests/module/ticket/run/wave/test_routing.py tests/module/ticket/run/factory/test_routing.py tests/module/ticket/review/fix/test_routing.py -n 2
```

The conventions:

```bash
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 35406 passed, 58 skipped, 1 warning.
- [mypy](tests-evidences/mypy.txt): no issues in 5459 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 37 files already formatted.
- [Onto develop](tests-evidences/onto-develop.txt): checked on a commit that holds `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): the check printed nothing.
- [Plan check](tests-evidences/plan-view.txt): the check printed nothing.
- [Verdict](tests-evidences/verdict.json): passed.

## 🧐 Assumptions accepted

- The tool names in the tests are real tool ids (`claude-code`, `codex`, `gemini`) served by stand-ins, because the configuration accepts only listed ids and stays validated.
- A tool counts as usable only when it is installed and headless.
- A missing adapter raises before anything is recorded, and lookup errors are not wrapped.
- The load test checks the path prefix and the cause, with or without a line number.
- A restart with no tool removes the earlier tool: the journal stores the tool of the last start.
- The model checks only the kebab-case shape of a tool name; the file class checks membership in `ai-tools`.
- A tool that is not installed is tested with an executable path that does not exist.
- A task keeps its tool through its end and its integration.
- A step performed twice keeps the tool of its latest run.
- The convention failures that went away on a rerun were caused by load; the full pytest evidence passes.
- Tools are compared exactly with the ids of `ai-tools`, and only the first unknown tool is refused.
- With no routing set, the run still builds one, so the journal records the first tool for each task; the change only adds data and old journals load.
- The gate still checks the first tool, an empty `ai-tools` still raises `SETicketToolMissing`, and an unusable configuration is now reported before the plan approval.
- `passed` is set only after the routing check, so a refused tool leaves no worktree change.
- `orchestrator.routing` is marked as Proposed in the READMEs, the code graph paragraph is left as it was, and the configuration README describes what the code does.
- The wording of the tool field stands, and provider, model and reasoning level are left to T5.25.
- The new constructor case in the exception catalogue test is normal upkeep: nothing is exempted or weakened (TKT-19).

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/plan/planning.py:201`](../../../src/hscaffold/module/ticket/plan/planning.py#L201), [`src/hscaffold/module/ticket/opening/opening.py:265`](../../../src/hscaffold/module/ticket/opening/opening.py#L265), [`src/hscaffold/module/rule/efficiency/writing/writing.py:90`](../../../src/hscaffold/module/rule/efficiency/writing/writing.py#L90), with their tests | The planner of `/ticket-plan`, the ticket writer and the efficiency analyst still start on the first tool, so a `planner` route loads and is then ignored. Route them through `AgentRouting.adapter_for` when no adapter is given, with a test for each. This is outside the approved plan (TKT-11), so it needs a ticket or a plan change the person approves. It does not hold the merge. |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Say that only the agents of a ticket run and a pack run wrapped in `RoutedStepPerformer` are routed, until the planner and ticket writer are. Say that `provider_for` is what the credit check's caller will use, since nothing calls it or `CreditCheck` yet. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | The status note says routing was built by T6.16; it should say T5.20. Also say a routing is built only when no adapter is given either. |
| [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md), [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | The examples use `claude` and `other-tool` as tool ids, which the configuration refuses. Use `claude-code`. |
| [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) | With no routing set and no adapter, the first tool is checked twice (gate, then routing check), one extra `--version` process per run. Skip the tools the gate checked, or the check when nothing is routed. |
| [`tests/engine/orchestrator/routing/tool/first.py`](../../../tests/engine/orchestrator/routing/tool/first.py), [`tests/engine/orchestrator/routing/tool/second.py`](../../../tests/engine/orchestrator/routing/tool/second.py), [`tests/engine/orchestrator/routing/pack/stand_in_first.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_first.py), [`tests/engine/orchestrator/routing/pack/stand_in_second.py`](../../../tests/engine/orchestrator/routing/pack/stand_in_second.py), [`tests/module/ticket/run/tool/first.py`](../../../tests/module/ticket/run/tool/first.py), [`tests/module/ticket/run/tool/second.py`](../../../tests/module/ticket/run/tool/second.py) | Merge the three pairs of stand-in tools into one shared pair and reuse it. |
| [`tests/module/ticket/run/run/test_routing.py`](../../../tests/module/ticket/run/run/test_routing.py) | Also check the reasoning level of each request, so the level part of criterion 1 is tested end to end. |
| [`src/hscaffold/model/core/config/orchestrator/config.py`](../../../src/hscaffold/model/core/config/orchestrator/config.py) | The Notes of `validate_routing` still say the check against `ai-tools` belongs to T5.20. Point them to `HarnessConfigFile._check_routing`, once T6.02, which holds the file, has merged. |
| [`src/hscaffold/engine/orchestrator/routing/routing.py`](../../../src/hscaffold/engine/orchestrator/routing/routing.py) | `provider_for` reads the class attribute `CATALOG_PROVIDER`. `OpenAgentAdapter` (T5.26, not committed yet) keeps its provider on the instance; read that when there is one. |
