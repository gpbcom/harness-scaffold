# 🎫 T5.11: Groups of tickets and the start rule

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold ticket plan`, `approve` and `run` take several references (a ticket, an epic or a phase) and treat them as one group: planned at once, approved once, run as the start rule allows.
- A ticket starts only when each prerequisite is done and no open ticket or live run holds one of its files. A ticket that shares only mergeable files with another starts at once, in its own worktree on its own branch.
- Done tickets are left out of the group, and the same references run again write no plan and start no ticket twice.
- Each language pack can declare its mergeable files, and the Python and TypeScript packs do, as data of `app.yaml`.

## 🏗️ How it works

1. **The command takes references:** `plan`, `approve` and `run` read a list of `REFS` and hand it to the group classes, in [`src/hscaffold/command/ticket/ticket.py:71-74`](../../../src/hscaffold/command/ticket/ticket.py#L71-L74) (registration) and [`src/hscaffold/command/ticket/ticket.py:108`](../../../src/hscaffold/command/ticket/ticket.py#L108) (`approve_tickets`).
2. **References become tickets:** `TicketGroup.is_single` tells whether the references are one ticket ([`src/hscaffold/module/ticket/group/group.py:145`](../../../src/hscaffold/module/ticket/group/group.py#L145)), `members` names the tickets of tickets, epics and phases and refuses an unknown reference ([`src/hscaffold/module/ticket/group/group.py:156`](../../../src/hscaffold/module/ticket/group/group.py#L156)), and `resolve` drops the done ones into `left_out` ([`src/hscaffold/module/ticket/group/group.py:191`](../../../src/hscaffold/module/ticket/group/group.py#L191)). The rows, with their prerequisites, come from the new `Roadmap.rows` ([`src/hscaffold/module/ticket/opening/roadmap/roadmap.py:329`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L329)).
3. **Plan:** `TicketGroupPlanning.plan` keeps every ticket that already has a plan ([`PLAN.md`](PLAN.md)) and plans the others in batches of `max_agents` ([`src/hscaffold/module/ticket/group/planning/planning.py:101`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L101)).
4. **Approve:** `TicketGroupApproval.approve` refuses each plan whose check finds a problem, asks the person once for the rest, and only then calls `TicketPlanFile.approve` ([`src/hscaffold/module/ticket/group/approval/approval.py:101`](../../../src/hscaffold/module/ticket/group/approval/approval.py#L101), [`src/hscaffold/module/ticket/plan/document/document.py:494`](../../../src/hscaffold/module/ticket/plan/document/document.py#L494)).
5. **Mergeable files:** `LanguagePack.mergeable_files` reads the pack's `mergeable-files` key of `app.yaml` ([`src/hscaffold/extension/pack/pack.py:106`](../../../src/hscaffold/extension/pack/pack.py#L106), data at [`src/hscaffold/conf/app.yaml:6939`](../../../src/hscaffold/conf/app.yaml#L6939) and [`src/hscaffold/conf/app.yaml:7139`](../../../src/hscaffold/conf/app.yaml#L7139)). `MergeableFileSet.files` adds the entries of every project (the readme files, `.graphify`, [`src/hscaffold/conf/app.yaml:7181`](../../../src/hscaffold/conf/app.yaml#L7181)) and `is_mergeable` matches a path against them ([`src/hscaffold/module/ticket/start/rule/mergeable/set.py:66`](../../../src/hscaffold/module/ticket/start/rule/mergeable/set.py#L66), [`src/hscaffold/module/ticket/start/rule/mergeable/set.py:106`](../../../src/hscaffold/module/ticket/start/rule/mergeable/set.py#L106)).
6. **The start rule judges one ticket:** `StartRule.judge` ([`src/hscaffold/module/ticket/start/rule/rule.py:212`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L212)) returns a `StartVerdict`:
   - **done** when the ticket is merged or finished (`DoneTickets`, [`src/hscaffold/module/ticket/start/rule/done/done.py:76`](../../../src/hscaffold/module/ticket/start/rule/done/done.py#L76) and [`src/hscaffold/module/ticket/start/rule/done/done.py:100`](../../../src/hscaffold/module/ticket/start/rule/done/done.py#L100)), and **review** when its journal is complete ([`src/hscaffold/module/ticket/start/rule/record/record.py:72`](../../../src/hscaffold/module/ticket/start/rule/record/record.py#L72));
   - **held**, with reasons, for an unapproved plan, a run already started, a prerequisite not done, a finished but unmerged prerequisite sharing a mergeable file ([`src/hscaffold/module/ticket/start/rule/rule.py:107`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L107)), a file held by an open ticket ([`src/hscaffold/module/ticket/start/rule/rule.py:134`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L134)) or the machine limits;
   - **ready**, in the main checkout, or in a worktree when every shared file is mergeable. `_kept` keeps only the holders that are outside the group or already started ([`src/hscaffold/module/ticket/start/rule/rule.py:161`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L161)).
7. **The run loop:** `TicketGroupRun.initialize` builds the rule and the rows ([`src/hscaffold/module/ticket/group/run/run.py:304`](../../../src/hscaffold/module/ticket/group/run/run.py#L304)); `_loop` judges every pending ticket in order, starts the ready ones as tasks, waits for one to end, and waits and polls when only the machine limit holds tickets ([`src/hscaffold/module/ticket/group/run/run.py:281`](../../../src/hscaffold/module/ticket/group/run/run.py#L281), [`src/hscaffold/module/ticket/group/run/run.py:254`](../../../src/hscaffold/module/ticket/group/run/run.py#L254), [`src/hscaffold/module/ticket/group/run/run.py:180`](../../../src/hscaffold/module/ticket/group/run/run.py#L180)). A held ticket is reported with its reasons at the end.
8. **One ticket given alone:** `run` first asks `_held_single`, which leaves a done ticket out (nothing runs, exit `SUCCESS`) and holds one whose prerequisites or files are not free, then runs the ticket's own `TicketRun` ([`src/hscaffold/module/ticket/group/run/run.py:204`](../../../src/hscaffold/module/ticket/group/run/run.py#L204), [`src/hscaffold/module/ticket/group/run/run.py:325`](../../../src/hscaffold/module/ticket/group/run/run.py#L325)).
9. **A worktree for a mergeable ticket:** `_execute` calls `TicketCheckout.create`, which adds `feature/<ID>` as a worktree beside the main checkout, from `origin/<development branch>` when it exists ([`src/hscaffold/module/ticket/group/run/run.py:244`](../../../src/hscaffold/module/ticket/group/run/run.py#L244), [`src/hscaffold/module/ticket/group/checkout/checkout.py:129`](../../../src/hscaffold/module/ticket/group/checkout/checkout.py#L129)).
10. **Merging a mergeable file:** `MergeableMerge.merge` takes the development text for a generated file and, for a list file, keeps the lines both sides added to the common base, refusing when a base line was changed or removed ([`src/hscaffold/module/ticket/group/merge/merge.py:71`](../../../src/hscaffold/module/ticket/group/merge/merge.py#L71)).

```mermaid
flowchart LR
    C[ticket plan, approve, run REFS] --> G[TicketGroup resolve]
    G --> R[TicketGroupRun loop]
    R --> S[StartRule judge]
    S -->|ready, checkout| T[TicketRun in main checkout]
    S -->|ready, worktree| W[TicketCheckout then TicketRun]
    S -->|held| H[reasons reported]
    S -->|done or review| L[left out]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) | Modified | [36](../../../docs/technical/interfaces/language-pack.md#L36), [51](../../../docs/technical/interfaces/language-pack.md#L51), [85](../../../docs/technical/interfaces/language-pack.md#L85) | +3 | −1 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [46-48](../../../src/hscaffold/command/README.md#L46), [558-559](../../../src/hscaffold/command/README.md#L558), [578-582](../../../src/hscaffold/command/README.md#L578), [796](../../../src/hscaffold/command/README.md#L796) | +11 | −3 |
| [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) | Modified | [6](../../../src/hscaffold/command/ticket/ticket.py#L6), [13-15](../../../src/hscaffold/command/ticket/ticket.py#L13), [27](../../../src/hscaffold/command/ticket/ticket.py#L27), [30](../../../src/hscaffold/command/ticket/ticket.py#L30), [38](../../../src/hscaffold/command/ticket/ticket.py#L38), [41](../../../src/hscaffold/command/ticket/ticket.py#L41), [65](../../../src/hscaffold/command/ticket/ticket.py#L65), [73](../../../src/hscaffold/command/ticket/ticket.py#L73), [96](../../../src/hscaffold/command/ticket/ticket.py#L96), [98](../../../src/hscaffold/command/ticket/ticket.py#L98), [102](../../../src/hscaffold/command/ticket/ticket.py#L102), [104-120](../../../src/hscaffold/command/ticket/ticket.py#L104), [126](../../../src/hscaffold/command/ticket/ticket.py#L126), [128](../../../src/hscaffold/command/ticket/ticket.py#L128), [132](../../../src/hscaffold/command/ticket/ticket.py#L132), [134-135](../../../src/hscaffold/command/ticket/ticket.py#L134), [removed after 16](../../../src/hscaffold/command/ticket/ticket.py#L16) | +35 | −14 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [64-67](../../../src/hscaffold/conf/README.md#L64), [104-105](../../../src/hscaffold/conf/README.md#L104), [112-124](../../../src/hscaffold/conf/README.md#L112) | +19 | −1 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [6939-6942](../../../src/hscaffold/conf/app.yaml#L6939), [7139-7141](../../../src/hscaffold/conf/app.yaml#L7139), [7181-7185](../../../src/hscaffold/conf/app.yaml#L7181) | +12 | −0 |
| [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py) | Modified | [10](../../../src/hscaffold/extension/pack/pack.py#L10), [19](../../../src/hscaffold/extension/pack/pack.py#L19), [106-126](../../../src/hscaffold/extension/pack/pack.py#L106) | +23 | −0 |
| [`src/hscaffold/model/extension/pack/merge/__init__.py`](../../../src/hscaffold/model/extension/pack/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/merge/enums.py`](../../../src/hscaffold/model/extension/pack/merge/enums.py) | Added | [1-17](../../../src/hscaffold/model/extension/pack/merge/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/pack/merge/file/__init__.py`](../../../src/hscaffold/model/extension/pack/merge/file/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/extension/pack/merge/file/exception/__init__.py`](../../../src/hscaffold/model/extension/pack/merge/file/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/extension/pack/merge/file/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py`](../../../src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/extension/pack/merge/file/exception/mergeable_file_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/extension/pack/merge/file/file.py`](../../../src/hscaffold/model/extension/pack/merge/file/file.py) | Added | [1-117](../../../src/hscaffold/model/extension/pack/merge/file/file.py#L1) | +117 | −0 |
| [`src/hscaffold/model/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/model/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +5530 | −4489 |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | Modified | [23-25](../../../src/hscaffold/model/module/ticket/README.md#L23), [55-56](../../../src/hscaffold/model/module/ticket/README.md#L55), [72-73](../../../src/hscaffold/model/module/ticket/README.md#L72), [109-111](../../../src/hscaffold/model/module/ticket/README.md#L109), [252](../../../src/hscaffold/model/module/ticket/README.md#L252) | +11 | −2 |
| [`src/hscaffold/model/module/ticket/start/__init__.py`](../../../src/hscaffold/model/module/ticket/start/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/start/enums.py`](../../../src/hscaffold/model/module/ticket/start/enums.py) | Added | [1-34](../../../src/hscaffold/model/module/ticket/start/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/model/module/ticket/start/verdict/__init__.py`](../../../src/hscaffold/model/module/ticket/start/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/ticket/start/verdict/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py`](../../../src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/ticket/start/verdict/exception/start_verdict_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/ticket/start/verdict/verdict.py`](../../../src/hscaffold/model/module/ticket/start/verdict/verdict.py) | Added | [1-146](../../../src/hscaffold/model/module/ticket/start/verdict/verdict.py#L1) | +146 | −0 |
| [`src/hscaffold/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +20570 | −14298 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [20-23](../../../src/hscaffold/module/ticket/README.md#L20), [65-68](../../../src/hscaffold/module/ticket/README.md#L65), [129-140](../../../src/hscaffold/module/ticket/README.md#L129), [543-614](../../../src/hscaffold/module/ticket/README.md#L543), [620-621](../../../src/hscaffold/module/ticket/README.md#L620), [649-663](../../../src/hscaffold/module/ticket/README.md#L649), [698-699](../../../src/hscaffold/module/ticket/README.md#L698), [738](../../../src/hscaffold/module/ticket/README.md#L738), [740-746](../../../src/hscaffold/module/ticket/README.md#L740), [755](../../../src/hscaffold/module/ticket/README.md#L755) | +120 | −5 |
| [`src/hscaffold/module/ticket/group/__init__.py`](../../../src/hscaffold/module/ticket/group/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/group/approval/__init__.py`](../../../src/hscaffold/module/ticket/group/approval/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/group/approval/approval.py`](../../../src/hscaffold/module/ticket/group/approval/approval.py) | Added | [1-136](../../../src/hscaffold/module/ticket/group/approval/approval.py#L1) | +136 | −0 |
| [`src/hscaffold/module/ticket/group/checkout/__init__.py`](../../../src/hscaffold/module/ticket/group/checkout/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/group/checkout/checkout.py`](../../../src/hscaffold/module/ticket/group/checkout/checkout.py) | Added | [1-156](../../../src/hscaffold/module/ticket/group/checkout/checkout.py#L1) | +156 | −0 |
| [`src/hscaffold/module/ticket/group/exception/__init__.py`](../../../src/hscaffold/module/ticket/group/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/module/ticket/group/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/module/ticket/group/exception/ticket_group_errors.py`](../../../src/hscaffold/module/ticket/group/exception/ticket_group_errors.py) | Added | [1-58](../../../src/hscaffold/module/ticket/group/exception/ticket_group_errors.py#L1) | +58 | −0 |
| [`src/hscaffold/module/ticket/group/group.py`](../../../src/hscaffold/module/ticket/group/group.py) | Added | [1-209](../../../src/hscaffold/module/ticket/group/group.py#L1) | +209 | −0 |
| [`src/hscaffold/module/ticket/group/merge/__init__.py`](../../../src/hscaffold/module/ticket/group/merge/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/group/merge/merge.py`](../../../src/hscaffold/module/ticket/group/merge/merge.py) | Added | [1-105](../../../src/hscaffold/module/ticket/group/merge/merge.py#L1) | +105 | −0 |
| [`src/hscaffold/module/ticket/group/planning/__init__.py`](../../../src/hscaffold/module/ticket/group/planning/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/group/planning/planning.py`](../../../src/hscaffold/module/ticket/group/planning/planning.py) | Added | [1-132](../../../src/hscaffold/module/ticket/group/planning/planning.py#L1) | +132 | −0 |
| [`src/hscaffold/module/ticket/group/run/__init__.py`](../../../src/hscaffold/module/ticket/group/run/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/group/run/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/group/run/factory/__init__.py`](../../../src/hscaffold/module/ticket/group/run/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/ticket/group/run/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/ticket/group/run/factory/factory.py`](../../../src/hscaffold/module/ticket/group/run/factory/factory.py) | Added | [1-66](../../../src/hscaffold/module/ticket/group/run/factory/factory.py#L1) | +66 | −0 |
| [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py) | Added | [1-354](../../../src/hscaffold/module/ticket/group/run/run.py#L1) | +354 | −0 |
| [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py) | Modified | [11](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L11), [231-232](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L231), [235](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L235), [238-248](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L238), [251](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L251), [260](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L260), [263-286](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L263), [290](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L290), [293](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L293), [328-344](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L328), [removed after 253](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L253) | +60 | −13 |
| [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py) | Modified | [494-503](../../../src/hscaffold/module/ticket/plan/document/document.py#L494) | +10 | −0 |
| [`src/hscaffold/module/ticket/start/__init__.py`](../../../src/hscaffold/module/ticket/start/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/done/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/done/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/done/done.py`](../../../src/hscaffold/module/ticket/start/rule/done/done.py) | Added | [1-125](../../../src/hscaffold/module/ticket/start/rule/done/done.py#L1) | +125 | −0 |
| [`src/hscaffold/module/ticket/start/rule/mergeable/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/mergeable/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/mergeable/set.py`](../../../src/hscaffold/module/ticket/start/rule/mergeable/set.py) | Added | [1-115](../../../src/hscaffold/module/ticket/start/rule/mergeable/set.py#L1) | +115 | −0 |
| [`src/hscaffold/module/ticket/start/rule/record/__init__.py`](../../../src/hscaffold/module/ticket/start/rule/record/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/start/rule/record/record.py`](../../../src/hscaffold/module/ticket/start/rule/record/record.py) | Added | [1-93](../../../src/hscaffold/module/ticket/start/rule/record/record.py#L1) | +93 | −0 |
| [`src/hscaffold/module/ticket/start/rule/rule.py`](../../../src/hscaffold/module/ticket/start/rule/rule.py) | Added | [1-256](../../../src/hscaffold/module/ticket/start/rule/rule.py#L1) | +256 | −0 |
| [`tests/command/ticket/helpers.py`](../../../tests/command/ticket/helpers.py) | Added | [1-124](../../../tests/command/ticket/helpers.py#L1) | +124 | −0 |
| [`tests/command/ticket/test_group.py`](../../../tests/command/ticket/test_group.py) | Added | [1-126](../../../tests/command/ticket/test_group.py#L1) | +126 | −0 |
| [`tests/contract/language/pack/contract.py`](../../../tests/contract/language/pack/contract.py) | Modified | [19-20](../../../tests/contract/language/pack/contract.py#L19), [147](../../../tests/contract/language/pack/contract.py#L147), [152-172](../../../tests/contract/language/pack/contract.py#L152) | +24 | −0 |
| [`tests/contract/language/pack/test_mergeable.py`](../../../tests/contract/language/pack/test_mergeable.py) | Added | [1-28](../../../tests/contract/language/pack/test_mergeable.py#L1) | +28 | −0 |
| [`tests/model/extension/pack/merge/file/test_file.py`](../../../tests/model/extension/pack/merge/file/test_file.py) | Added | [1-93](../../../tests/model/extension/pack/merge/file/test_file.py#L1) | +93 | −0 |
| [`tests/model/extension/pack/merge/test_enums.py`](../../../tests/model/extension/pack/merge/test_enums.py) | Added | [1-27](../../../tests/model/extension/pack/merge/test_enums.py#L1) | +27 | −0 |
| [`tests/model/module/ticket/start/test_enums.py`](../../../tests/model/module/ticket/start/test_enums.py) | Added | [1-29](../../../tests/model/module/ticket/start/test_enums.py#L1) | +29 | −0 |
| [`tests/model/module/ticket/start/verdict/test_verdict.py`](../../../tests/model/module/ticket/start/verdict/test_verdict.py) | Added | [1-141](../../../tests/model/module/ticket/start/verdict/test_verdict.py#L1) | +141 | −0 |
| [`tests/module/ticket/group/approval/test_approval.py`](../../../tests/module/ticket/group/approval/test_approval.py) | Added | [1-139](../../../tests/module/ticket/group/approval/test_approval.py#L1) | +139 | −0 |
| [`tests/module/ticket/group/checkout/test_checkout.py`](../../../tests/module/ticket/group/checkout/test_checkout.py) | Added | [1-100](../../../tests/module/ticket/group/checkout/test_checkout.py#L1) | +100 | −0 |
| [`tests/module/ticket/group/helpers.py`](../../../tests/module/ticket/group/helpers.py) | Added | [1-112](../../../tests/module/ticket/group/helpers.py#L1) | +112 | −0 |
| [`tests/module/ticket/group/merge/test_merge.py`](../../../tests/module/ticket/group/merge/test_merge.py) | Added | [1-51](../../../tests/module/ticket/group/merge/test_merge.py#L1) | +51 | −0 |
| [`tests/module/ticket/group/planning/helpers.py`](../../../tests/module/ticket/group/planning/helpers.py) | Added | [1-97](../../../tests/module/ticket/group/planning/helpers.py#L1) | +97 | −0 |
| [`tests/module/ticket/group/planning/test_planning.py`](../../../tests/module/ticket/group/planning/test_planning.py) | Added | [1-101](../../../tests/module/ticket/group/planning/test_planning.py#L1) | +101 | −0 |
| [`tests/module/ticket/group/run/factory/test_factory.py`](../../../tests/module/ticket/group/run/factory/test_factory.py) | Added | [1-29](../../../tests/module/ticket/group/run/factory/test_factory.py#L1) | +29 | −0 |
| [`tests/module/ticket/group/run/helpers.py`](../../../tests/module/ticket/group/run/helpers.py) | Added | [1-111](../../../tests/module/ticket/group/run/helpers.py#L1) | +111 | −0 |
| [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py) | Added | [1-186](../../../tests/module/ticket/group/run/test_run.py#L1) | +186 | −0 |
| [`tests/module/ticket/group/test_group.py`](../../../tests/module/ticket/group/test_group.py) | Added | [1-184](../../../tests/module/ticket/group/test_group.py#L1) | +184 | −0 |
| [`tests/module/ticket/opening/roadmap/test_rows.py`](../../../tests/module/ticket/opening/roadmap/test_rows.py) | Added | [1-103](../../../tests/module/ticket/opening/roadmap/test_rows.py#L1) | +103 | −0 |
| [`tests/module/ticket/plan/document/test_approve.py`](../../../tests/module/ticket/plan/document/test_approve.py) | Added | [1-59](../../../tests/module/ticket/plan/document/test_approve.py#L1) | +59 | −0 |
| [`tests/module/ticket/start/rule/done/test_done.py`](../../../tests/module/ticket/start/rule/done/test_done.py) | Added | [1-86](../../../tests/module/ticket/start/rule/done/test_done.py#L1) | +86 | −0 |
| [`tests/module/ticket/start/rule/mergeable/test_set.py`](../../../tests/module/ticket/start/rule/mergeable/test_set.py) | Added | [1-91](../../../tests/module/ticket/start/rule/mergeable/test_set.py#L1) | +91 | −0 |
| [`tests/module/ticket/start/rule/record/test_record.py`](../../../tests/module/ticket/start/rule/record/test_record.py) | Added | [1-79](../../../tests/module/ticket/start/rule/record/test_record.py#L1) | +79 | −0 |
| [`tests/module/ticket/start/rule/rule/conftest.py`](../../../tests/module/ticket/start/rule/rule/conftest.py) | Added | [1-26](../../../tests/module/ticket/start/rule/rule/conftest.py#L1) | +26 | −0 |
| [`tests/module/ticket/start/rule/rule/helpers.py`](../../../tests/module/ticket/start/rule/rule/helpers.py) | Added | [1-130](../../../tests/module/ticket/start/rule/rule/helpers.py#L1) | +130 | −0 |
| [`tests/module/ticket/start/rule/rule/test_lock.py`](../../../tests/module/ticket/start/rule/rule/test_lock.py) | Added | [1-81](../../../tests/module/ticket/start/rule/rule/test_lock.py#L1) | +81 | −0 |
| [`tests/module/ticket/start/rule/rule/test_mergeable.py`](../../../tests/module/ticket/start/rule/rule/test_mergeable.py) | Added | [1-43](../../../tests/module/ticket/start/rule/rule/test_mergeable.py#L1) | +43 | −0 |
| [`tests/module/ticket/start/rule/rule/test_prerequisite.py`](../../../tests/module/ticket/start/rule/rule/test_prerequisite.py) | Added | [1-43](../../../tests/module/ticket/start/rule/rule/test_prerequisite.py#L1) | +43 | −0 |
| [`tests/module/ticket/start/rule/rule/test_state.py`](../../../tests/module/ticket/start/rule/rule/test_state.py) | Added | [1-70](../../../tests/module/ticket/start/rule/rule/test_state.py#L1) | +70 | −0 |
| **78 files** | | | **+31147** | **−18826** |
<!-- /changes -->

- [`src/hscaffold/model/extension/pack/merge/`](../../../src/hscaffold/model/extension/pack/merge/file/file.py): the `MergeableFile` model (pattern, kind, command) with its validators and exceptions, and the `MergeKind` enum ([`src/hscaffold/model/extension/pack/merge/enums.py`](../../../src/hscaffold/model/extension/pack/merge/enums.py)). A list file may carry no command ([`src/hscaffold/model/extension/pack/merge/file/file.py:103`](../../../src/hscaffold/model/extension/pack/merge/file/file.py#L103)).
- [`src/hscaffold/model/module/ticket/start/`](../../../src/hscaffold/model/module/ticket/start/verdict/verdict.py): the `StartVerdict` model and the `StartState` and `StartPlace` enums ([`src/hscaffold/model/module/ticket/start/enums.py`](../../../src/hscaffold/model/module/ticket/start/enums.py)). A verdict's state and place must agree ([`src/hscaffold/model/module/ticket/start/verdict/verdict.py:129`](../../../src/hscaffold/model/module/ticket/start/verdict/verdict.py#L129)).
- [`src/hscaffold/module/ticket/start/rule/`](../../../src/hscaffold/module/ticket/start/rule/rule.py): the start rule and its parts: done tickets, run record and mergeable set (step 6 above).
- [`src/hscaffold/module/ticket/group/`](../../../src/hscaffold/module/ticket/group/group.py): group resolution, planning, approval, run, worktree checkout, merge and the group errors ([`src/hscaffold/module/ticket/group/exception/ticket_group_errors.py`](../../../src/hscaffold/module/ticket/group/exception/ticket_group_errors.py)).
- [`src/hscaffold/extension/pack/pack.py`](../../../src/hscaffold/extension/pack/pack.py), lines [`106-125`](../../../src/hscaffold/extension/pack/pack.py#L106-L125): the optional `mergeable_files()`, empty by default.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml): the mergeable lists of the two packs and of every project (lines 6939, 7139, 7181).
- [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py): `plan` and `run` take `REFS`, and the new `approve` command (lines 71-74, 93-130).
- [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py): `rows()` and the graph read once ([`src/hscaffold/module/ticket/opening/roadmap/roadmap.py:239`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L239)); [`src/hscaffold/module/ticket/plan/document/document.py:494`](../../../src/hscaffold/module/ticket/plan/document/document.py#L494): `TicketPlanFile.approve`.
- READMEs and graphs: [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) and [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) say what the code now does (TKT-29); the two `.graphify/graph.svg` files are redrawn.
- [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md), lines [`36`](../../../docs/technical/interfaces/language-pack.md#L36), [`51`](../../../docs/technical/interfaces/language-pack.md#L51) and [`85`](../../../docs/technical/interfaces/language-pack.md#L85): the interface page lists `mergeable_files` and the `MergeableFile` model.
- Tests: [`tests/module/ticket/start/rule/`](../../../tests/module/ticket/start/rule/rule/test_state.py) for the rule, [`tests/module/ticket/group/`](../../../tests/module/ticket/group/test_group.py) for the group flows (the run tests are in [`tests/module/ticket/group/run/test_run.py`](../../../tests/module/ticket/group/run/test_run.py)), [`tests/command/ticket/test_group.py`](../../../tests/command/ticket/test_group.py) for the command, [`tests/contract/language/pack/test_mergeable.py`](../../../tests/contract/language/pack/test_mergeable.py) and [`tests/contract/language/pack/contract.py:152`](../../../tests/contract/language/pack/contract.py#L152) for the pack contract, and tests of the two models and their enums under `tests/model/`.

## 🧪 How to test it

```bash
uv run pytest tests/module/ticket/start tests/module/ticket/group tests/command/ticket tests/contract/language/pack -n 2
uv run pytest tests/model/extension/pack/merge tests/model/module/ticket/start -n 2
uv run pytest tests/convention -n 2
```

The first runs the start rule, the group flows, the command and the pack contract; the second the two models; the third the convention rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 24009 passed, 30 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 3506 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 70 files already formatted.
- [onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds `origin/develop`.
- [verdict](tests-evidences/verdict.json), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): the gate result and the planner's facts ([planner facts](tests-evidences/planner-facts.md), [review findings](tests-evidences/review-findings.json)).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/group/run/run.py`](../../../src/hscaffold/module/ticket/group/run/run.py#L205) | `_held_single` now also leaves a done ticket out, but its summary line still reads "Tell whether the one ticket is held by a prerequisite or a file". Reword it, for example "Tell whether the one ticket must not run: held by a prerequisite or a file, or done and left out." |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md#L578) | The rewrapped `approve REFS` bullet has a line past 120 characters. Rewrap it to match the lines around it. No check fails on this. |
