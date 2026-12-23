# 🎫 T6.09: Claim a ticket

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A verified person claims one or more tickets with `hscaffold claim take`, and the claim is written on the board item as its assignee.
- A second claim on a held ticket is refused, exits non-zero and shows the claim conflict screen that names the holder. The holder claiming again changes nothing and exits zero.
- The holder hands a ticket over to another person (`handover`), releases it (`release`), and claims left idle for seven days are released (`idle`).
- GitHub Projects, Jira and GitLab issues now read, set and remove the assignee of an item, never from `git config`.

## 🏗️ How it works

1. **Command:** the `claim` group holds no logic. Each sub-command builds a `TicketClaim` and calls it, in [`src/hscaffold/command/claim.py:56`](../../../src/hscaffold/command/claim.py#L56) and [`:70`](../../../src/hscaffold/command/claim.py#L70). The group is registered in [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py).
2. **Who claims:** `Claimant.verified` asks the identity for the verified account and its person, and refuses an unverified one before anything is written, in [`src/hscaffold/module/board/claim/person/person.py:55`](../../../src/hscaffold/module/board/claim/person/person.py#L55).
3. **Reading the item:** `ClaimItem.read` reads the board item and its assignee from the tool, in [`src/hscaffold/module/board/claim/item/item.py:77`](../../../src/hscaffold/module/board/claim/item/item.py#L77). `TicketClaim.take` loops over the tickets, in [`src/hscaffold/module/board/claim/claim.py:343`](../../../src/hscaffold/module/board/claim/claim.py#L343), and `_take_one` handles one, in [`src/hscaffold/module/board/claim/claim.py:278`](../../../src/hscaffold/module/board/claim/claim.py#L278).
4. **Finding the holder:** `_holder` tries the handle, person id and accounts as a fast path, then compares the tool account id of the local claim's person and of each active person with the assignee id, in [`src/hscaffold/module/board/claim/claim.py:152`](../../../src/hscaffold/module/board/claim/claim.py#L152), through `_account_matches` at [`:135`](../../../src/hscaffold/module/board/claim/claim.py#L135). Real adapters give only an account id, so the id match is the one that counts.
5. **Free, held, idle or take-over:** a free item is assigned. The holder claiming again returns at once. A claim idle past the limit, or a `--take-over` by a role that allows it, unassigns first. Anything else builds the conflict and shows the screen, in [`src/hscaffold/module/board/claim/claim.py:296-335`](../../../src/hscaffold/module/board/claim/claim.py#L296-L335).
6. **Idle rule:** `IdleClaim.last_activity` takes the newer of the claim's activity and the modification time of the ticket's progress file. `is_idle` is false with a pull request or an item in review, in [`src/hscaffold/module/board/claim/idle/idle.py:46`](../../../src/hscaffold/module/board/claim/idle/idle.py#L46) and [`:63`](../../../src/hscaffold/module/board/claim/idle/idle.py#L63).
7. **Writing the claim:** `ClaimItem.assign` calls the adapter `assign`, then reads the assignee back and raises `SEClaimRaced` when another account won, in [`src/hscaffold/module/board/claim/item/item.py:138`](../../../src/hscaffold/module/board/claim/item/item.py#L138). `_record` then saves the local record through [`src/hscaffold/module/board/claim/file/file.py:106`](../../../src/hscaffold/module/board/claim/file/file.py#L106), in the person's own git folder.
8. **Conflict screen:** `ClaimConflictScreen.show` prints `refused <ticket> <title>`, the holder, the age and what to do, and returns failure, in [`src/hscaffold/module/board/claim/conflict/conflict.py:97`](../../../src/hscaffold/module/board/claim/conflict/conflict.py#L97).
9. **Hand over, release and idle release:** [`hand_over`](../../../src/hscaffold/module/board/claim/claim.py#L362) unassigns then assigns the receiver found by `Claimant.receiver` ([`person.py:84`](../../../src/hscaffold/module/board/claim/person/person.py#L84)). [`release`](../../../src/hscaffold/module/board/claim/claim.py#L397) unassigns and drops the record. [`release_idle`](../../../src/hscaffold/module/board/claim/claim.py#L428) walks the recorded claims and releases the idle ones.
10. **The adapters:** the tool interface gains `assignee`, `assign`, `unassign` and `find_account`, in [`src/hscaffold/extension/adapter/pm/tool.py:254`](../../../src/hscaffold/extension/adapter/pm/tool.py#L254) and [`:366-395`](../../../src/hscaffold/extension/adapter/pm/tool.py#L366-L395). The base `ItemAssignee` checks the holder against the wanted account and raises `SEProjectToolClaimedError` when another holds it ([`src/hscaffold/extension/adapter/pm/assignee.py:49`](../../../src/hscaffold/extension/adapter/pm/assignee.py#L49)). Each adapter reads its own raw issue: [GitHub](../../../src/hscaffold/extension/adapter/pm/github/assignee/assignee.py#L38), [Jira](../../../src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py#L38) and [GitLab](../../../src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py#L44).

```mermaid
flowchart LR
    C[command/claim.py] --> T[TicketClaim]
    T --> P[Claimant: verified person]
    T --> I[ClaimItem]
    I --> A[ProjectToolAdapter assign / assignee / unassign]
    T --> S[ClaimConflictScreen]
    T --> F[ClaimFile claims.json]
    T --> D[IdleClaim]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md) | Modified | [37-41](../../../docs/technical/interfaces/pm-tool.md#L37), [91-92](../../../docs/technical/interfaces/pm-tool.md#L91) | +7 | −0 |
| [`packaging/install/install.sh`](../../../packaging/install/install.sh) | Modified | ➖ | +0 | −0 |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [113](../../../src/hscaffold/command/README.md#L113), [288-297](../../../src/hscaffold/command/README.md#L288), [315](../../../src/hscaffold/command/README.md#L315), [329-331](../../../src/hscaffold/command/README.md#L329), [755](../../../src/hscaffold/command/README.md#L755), [805](../../../src/hscaffold/command/README.md#L805), [1078-1083](../../../src/hscaffold/command/README.md#L1078) | +23 | −2 |
| [`src/hscaffold/command/claim.py`](../../../src/hscaffold/command/claim.py) | Added | [1-131](../../../src/hscaffold/command/claim.py#L1) | +131 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [14](../../../src/hscaffold/command/hscaffold.py#L14), [104](../../../src/hscaffold/command/hscaffold.py#L104), [132](../../../src/hscaffold/command/hscaffold.py#L132) | +3 | −1 |
| [`src/hscaffold/core/config/README.md`](../../../src/hscaffold/core/config/README.md) | Modified | [238-246](../../../src/hscaffold/core/config/README.md#L238), [289](../../../src/hscaffold/core/config/README.md#L289), [removed after 287](../../../src/hscaffold/core/config/README.md#L287) | +10 | −13 |
| [`src/hscaffold/core/config/file.py`](../../../src/hscaffold/core/config/file.py) | Modified | [23](../../../src/hscaffold/core/config/file.py#L23), [311](../../../src/hscaffold/core/config/file.py#L311) | +2 | −2 |
| `src/hscaffold/core/config/people/line/line.py` | Deleted | ➖ deleted | +0 | −64 |
| [`src/hscaffold/core/config/people/people.py`](../../../src/hscaffold/core/config/people/people.py) | Renamed from `src/hscaffold/core/config/people/account/account.py` | [8-10](../../../src/hscaffold/core/config/people/people.py#L8), [19-20](../../../src/hscaffold/core/config/people/people.py#L19), [23-24](../../../src/hscaffold/core/config/people/people.py#L23), [27](../../../src/hscaffold/core/config/people/people.py#L27), [31-32](../../../src/hscaffold/core/config/people/people.py#L31), [35](../../../src/hscaffold/core/config/people/people.py#L35), [62-94](../../../src/hscaffold/core/config/people/people.py#L62), [110](../../../src/hscaffold/core/config/people/people.py#L110), [112](../../../src/hscaffold/core/config/people/people.py#L112), [115-118](../../../src/hscaffold/core/config/people/people.py#L115), [126](../../../src/hscaffold/core/config/people/people.py#L126), [130](../../../src/hscaffold/core/config/people/people.py#L130), [146](../../../src/hscaffold/core/config/people/people.py#L146), [removed after 12](../../../src/hscaffold/core/config/people/people.py#L12), [removed after 38](../../../src/hscaffold/core/config/people/people.py#L38) | +53 | −26 |
| [`src/hscaffold/extension/adapter/pm/README.md`](../../../src/hscaffold/extension/adapter/pm/README.md) | Modified | [160-167](../../../src/hscaffold/extension/adapter/pm/README.md#L160), [207-208](../../../src/hscaffold/extension/adapter/pm/README.md#L207) | +10 | −1 |
| [`src/hscaffold/extension/adapter/pm/assignee.py`](../../../src/hscaffold/extension/adapter/pm/assignee.py) | Added | [1-73](../../../src/hscaffold/extension/adapter/pm/assignee.py#L1) | +73 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/README.md`](../../../src/hscaffold/extension/adapter/pm/github/README.md) | Modified | [170-176](../../../src/hscaffold/extension/adapter/pm/github/README.md#L170), [211-212](../../../src/hscaffold/extension/adapter/pm/github/README.md#L211) | +9 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/assignee/__init__.py`](../../../src/hscaffold/extension/adapter/pm/github/assignee/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/assignee/assignee.py`](../../../src/hscaffold/extension/adapter/pm/github/assignee/assignee.py) | Added | [1-64](../../../src/hscaffold/extension/adapter/pm/github/assignee/assignee.py#L1) | +64 | −0 |
| [`src/hscaffold/extension/adapter/pm/github/github.py`](../../../src/hscaffold/extension/adapter/pm/github/github.py) | Modified | [12](../../../src/hscaffold/extension/adapter/pm/github/github.py#L12), [61](../../../src/hscaffold/extension/adapter/pm/github/github.py#L61), [115](../../../src/hscaffold/extension/adapter/pm/github/github.py#L115), [371](../../../src/hscaffold/extension/adapter/pm/github/github.py#L371), [1026-1029](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1026), [removed after 28](../../../src/hscaffold/extension/adapter/pm/github/github.py#L28), [removed after 359](../../../src/hscaffold/extension/adapter/pm/github/github.py#L359) | +8 | −16 |
| [`src/hscaffold/extension/adapter/pm/gitlab/README.md`](../../../src/hscaffold/extension/adapter/pm/gitlab/README.md) | Modified | [148-154](../../../src/hscaffold/extension/adapter/pm/gitlab/README.md#L148), [186-187](../../../src/hscaffold/extension/adapter/pm/gitlab/README.md#L186) | +9 | −0 |
| [`src/hscaffold/extension/adapter/pm/gitlab/assignee/__init__.py`](../../../src/hscaffold/extension/adapter/pm/gitlab/assignee/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py`](../../../src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py) | Added | [1-60](../../../src/hscaffold/extension/adapter/pm/gitlab/assignee/assignee.py#L1) | +60 | −0 |
| [`src/hscaffold/extension/adapter/pm/gitlab/gitlab.py`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py) | Modified | [11](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L11), [56](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L56), [109](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L109), [730-732](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L730), [removed after 29](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py#L29) | +6 | −13 |
| [`src/hscaffold/extension/adapter/pm/jira/README.md`](../../../src/hscaffold/extension/adapter/pm/jira/README.md) | Modified | [164-170](../../../src/hscaffold/extension/adapter/pm/jira/README.md#L164), [259-260](../../../src/hscaffold/extension/adapter/pm/jira/README.md#L259) | +9 | −0 |
| [`src/hscaffold/extension/adapter/pm/jira/assignee/__init__.py`](../../../src/hscaffold/extension/adapter/pm/jira/assignee/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py`](../../../src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py) | Added | [1-61](../../../src/hscaffold/extension/adapter/pm/jira/assignee/assignee.py#L1) | +61 | −0 |
| [`src/hscaffold/extension/adapter/pm/jira/jira.py`](../../../src/hscaffold/extension/adapter/pm/jira/jira.py) | Modified | [13](../../../src/hscaffold/extension/adapter/pm/jira/jira.py#L13), [827-831](../../../src/hscaffold/extension/adapter/pm/jira/jira.py#L827), [removed after 31](../../../src/hscaffold/extension/adapter/pm/jira/jira.py#L31) | +6 | −11 |
| [`src/hscaffold/extension/adapter/pm/tool.py`](../../../src/hscaffold/extension/adapter/pm/tool.py) | Modified | [254-273](../../../src/hscaffold/extension/adapter/pm/tool.py#L254) | +20 | −0 |
| [`src/hscaffold/model/module/board/README.md`](../../../src/hscaffold/model/module/board/README.md) | Modified | [16-17](../../../src/hscaffold/model/module/board/README.md#L16), [33-38](../../../src/hscaffold/model/module/board/README.md#L33), [75-78](../../../src/hscaffold/model/module/board/README.md#L75), [113-121](../../../src/hscaffold/model/module/board/README.md#L113), [216-255](../../../src/hscaffold/model/module/board/README.md#L216), [301-311](../../../src/hscaffold/model/module/board/README.md#L301) | +72 | −1 |
| [`src/hscaffold/model/module/board/claim/__init__.py`](../../../src/hscaffold/model/module/board/claim/__init__.py) | Renamed from `src/hscaffold/core/config/people/account/__init__.py` | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/claim/conflict/__init__.py`](../../../src/hscaffold/model/module/board/claim/conflict/__init__.py) | Renamed from `src/hscaffold/core/config/people/line/__init__.py` | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/board/claim/conflict/conflict.py`](../../../src/hscaffold/model/module/board/claim/conflict/conflict.py) | Added | [1-187](../../../src/hscaffold/model/module/board/claim/conflict/conflict.py#L1) | +187 | −0 |
| [`src/hscaffold/model/module/board/claim/conflict/exception/__init__.py`](../../../src/hscaffold/model/module/board/claim/conflict/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/board/claim/conflict/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/board/claim/conflict/exception/claim_conflict_exceptions.py`](../../../src/hscaffold/model/module/board/claim/conflict/exception/claim_conflict_exceptions.py) | Added | [1-28](../../../src/hscaffold/model/module/board/claim/conflict/exception/claim_conflict_exceptions.py#L1) | +28 | −0 |
| [`src/hscaffold/model/module/board/claim/enums.py`](../../../src/hscaffold/model/module/board/claim/enums.py) | Added | [1-34](../../../src/hscaffold/model/module/board/claim/enums.py#L1) | +34 | −0 |
| [`src/hscaffold/model/module/board/claim/record/__init__.py`](../../../src/hscaffold/model/module/board/claim/record/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/claim/record/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/claim/record/exception/__init__.py`](../../../src/hscaffold/model/module/board/claim/record/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/board/claim/record/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/board/claim/record/exception/claim_record_exceptions.py`](../../../src/hscaffold/model/module/board/claim/record/exception/claim_record_exceptions.py) | Added | [1-40](../../../src/hscaffold/model/module/board/claim/record/exception/claim_record_exceptions.py#L1) | +40 | −0 |
| [`src/hscaffold/model/module/board/claim/record/record.py`](../../../src/hscaffold/model/module/board/claim/record/record.py) | Added | [1-247](../../../src/hscaffold/model/module/board/claim/record/record.py#L1) | +247 | −0 |
| [`src/hscaffold/model/module/board/claim/register/__init__.py`](../../../src/hscaffold/model/module/board/claim/register/__init__.py) | Added | [1](../../../src/hscaffold/model/module/board/claim/register/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/board/claim/register/exception/__init__.py`](../../../src/hscaffold/model/module/board/claim/register/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/board/claim/register/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/board/claim/register/exception/claim_register_exceptions.py`](../../../src/hscaffold/model/module/board/claim/register/exception/claim_register_exceptions.py) | Added | [1-16](../../../src/hscaffold/model/module/board/claim/register/exception/claim_register_exceptions.py#L1) | +16 | −0 |
| [`src/hscaffold/model/module/board/claim/register/register.py`](../../../src/hscaffold/model/module/board/claim/register/register.py) | Added | [1-116](../../../src/hscaffold/model/module/board/claim/register/register.py#L1) | +116 | −0 |
| [`src/hscaffold/module/board/README.md`](../../../src/hscaffold/module/board/README.md) | Modified | [23-25](../../../src/hscaffold/module/board/README.md#L23), [55](../../../src/hscaffold/module/board/README.md#L55), [103-122](../../../src/hscaffold/module/board/README.md#L103), [234-274](../../../src/hscaffold/module/board/README.md#L234), [514-521](../../../src/hscaffold/module/board/README.md#L514), [removed after 66](../../../src/hscaffold/module/board/README.md#L66) | +73 | −3 |
| [`src/hscaffold/module/board/claim/__init__.py`](../../../src/hscaffold/module/board/claim/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/claim.py`](../../../src/hscaffold/module/board/claim/claim.py) | Added | [1-450](../../../src/hscaffold/module/board/claim/claim.py#L1) | +450 | −0 |
| [`src/hscaffold/module/board/claim/conflict/__init__.py`](../../../src/hscaffold/module/board/claim/conflict/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/conflict/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/conflict/conflict.py`](../../../src/hscaffold/module/board/claim/conflict/conflict.py) | Added | [1-127](../../../src/hscaffold/module/board/claim/conflict/conflict.py#L1) | +127 | −0 |
| [`src/hscaffold/module/board/claim/exception/__init__.py`](../../../src/hscaffold/module/board/claim/exception/__init__.py) | Added | [1-35](../../../src/hscaffold/module/board/claim/exception/__init__.py#L1) | +35 | −0 |
| [`src/hscaffold/module/board/claim/exception/claim_errors.py`](../../../src/hscaffold/module/board/claim/exception/claim_errors.py) | Added | [1-148](../../../src/hscaffold/module/board/claim/exception/claim_errors.py#L1) | +148 | −0 |
| [`src/hscaffold/module/board/claim/file/__init__.py`](../../../src/hscaffold/module/board/claim/file/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/file/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/file/file.py`](../../../src/hscaffold/module/board/claim/file/file.py) | Added | [1-128](../../../src/hscaffold/module/board/claim/file/file.py#L1) | +128 | −0 |
| [`src/hscaffold/module/board/claim/idle/__init__.py`](../../../src/hscaffold/module/board/claim/idle/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/idle/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/idle/idle.py`](../../../src/hscaffold/module/board/claim/idle/idle.py) | Added | [1-80](../../../src/hscaffold/module/board/claim/idle/idle.py#L1) | +80 | −0 |
| [`src/hscaffold/module/board/claim/item/__init__.py`](../../../src/hscaffold/module/board/claim/item/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/item/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/item/item.py`](../../../src/hscaffold/module/board/claim/item/item.py) | Added | [1-211](../../../src/hscaffold/module/board/claim/item/item.py#L1) | +211 | −0 |
| [`src/hscaffold/module/board/claim/person/__init__.py`](../../../src/hscaffold/module/board/claim/person/__init__.py) | Added | [1](../../../src/hscaffold/module/board/claim/person/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/board/claim/person/person.py`](../../../src/hscaffold/module/board/claim/person/person.py) | Added | [1-117](../../../src/hscaffold/module/board/claim/person/person.py#L1) | +117 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/team/team.py`](../../../src/hscaffold/module/lifecycle/doctor/team/team.py) | Modified | [9](../../../src/hscaffold/module/lifecycle/doctor/team/team.py#L9), [34](../../../src/hscaffold/module/lifecycle/doctor/team/team.py#L34), [68](../../../src/hscaffold/module/lifecycle/doctor/team/team.py#L68), [86](../../../src/hscaffold/module/lifecycle/doctor/team/team.py#L86) | +4 | −4 |
| [`tests/command/claim/conftest.py`](../../../tests/command/claim/conftest.py) | Added | [1-97](../../../tests/command/claim/conftest.py#L1) | +97 | −0 |
| [`tests/command/claim/stand_in_tool.py`](../../../tests/command/claim/stand_in_tool.py) | Added | [1-51](../../../tests/command/claim/stand_in_tool.py#L1) | +51 | −0 |
| [`tests/command/claim/test_claim.py`](../../../tests/command/claim/test_claim.py) | Added | [1-100](../../../tests/command/claim/test_claim.py#L1) | +100 | −0 |
| `tests/core/config/people/account/test_account.py` | Deleted | ➖ deleted | +0 | −120 |
| `tests/core/config/people/line/test_line.py` | Deleted | ➖ deleted | +0 | −92 |
| [`tests/core/config/people/test_people.py`](../../../tests/core/config/people/test_people.py) | Added | [1-210](../../../tests/core/config/people/test_people.py#L1) | +210 | −0 |
| [`tests/extension/adapter/pm/assignee/stand_in_assignee.py`](../../../tests/extension/adapter/pm/assignee/stand_in_assignee.py) | Added | [1-35](../../../tests/extension/adapter/pm/assignee/stand_in_assignee.py#L1) | +35 | −0 |
| [`tests/extension/adapter/pm/assignee/test_assignee.py`](../../../tests/extension/adapter/pm/assignee/test_assignee.py) | Added | [1-80](../../../tests/extension/adapter/pm/assignee/test_assignee.py#L1) | +80 | −0 |
| [`tests/extension/adapter/pm/assignee/test_github.py`](../../../tests/extension/adapter/pm/assignee/test_github.py) | Added | [1-176](../../../tests/extension/adapter/pm/assignee/test_github.py#L1) | +176 | −0 |
| [`tests/extension/adapter/pm/assignee/test_gitlab.py`](../../../tests/extension/adapter/pm/assignee/test_gitlab.py) | Added | [1-165](../../../tests/extension/adapter/pm/assignee/test_gitlab.py#L1) | +165 | −0 |
| [`tests/extension/adapter/pm/assignee/test_jira.py`](../../../tests/extension/adapter/pm/assignee/test_jira.py) | Added | [1-171](../../../tests/extension/adapter/pm/assignee/test_jira.py#L1) | +171 | −0 |
| [`tests/extension/adapter/pm/gitlab/test_gitlab.py`](../../../tests/extension/adapter/pm/gitlab/test_gitlab.py) | Modified | [25-29](../../../tests/extension/adapter/pm/gitlab/test_gitlab.py#L25) | +5 | −1 |
| [`tests/model/module/board/claim/conflict/test_conflict.py`](../../../tests/model/module/board/claim/conflict/test_conflict.py) | Added | [1-168](../../../tests/model/module/board/claim/conflict/test_conflict.py#L1) | +168 | −0 |
| [`tests/model/module/board/claim/record/test_record.py`](../../../tests/model/module/board/claim/record/test_record.py) | Added | [1-184](../../../tests/model/module/board/claim/record/test_record.py#L1) | +184 | −0 |
| [`tests/model/module/board/claim/register/test_register.py`](../../../tests/model/module/board/claim/register/test_register.py) | Added | [1-120](../../../tests/model/module/board/claim/register/test_register.py#L1) | +120 | −0 |
| [`tests/model/module/board/claim/test_enums.py`](../../../tests/model/module/board/claim/test_enums.py) | Added | [1-40](../../../tests/model/module/board/claim/test_enums.py#L1) | +40 | −0 |
| [`tests/module/board/claim/claim/conftest.py`](../../../tests/module/board/claim/claim/conftest.py) | Added | [1-53](../../../tests/module/board/claim/claim/conftest.py#L1) | +53 | −0 |
| [`tests/module/board/claim/claim/helpers.py`](../../../tests/module/board/claim/claim/helpers.py) | Added | [1-114](../../../tests/module/board/claim/claim/helpers.py#L1) | +114 | −0 |
| [`tests/module/board/claim/claim/test_hand_over.py`](../../../tests/module/board/claim/claim/test_hand_over.py) | Added | [1-66](../../../tests/module/board/claim/claim/test_hand_over.py#L1) | +66 | −0 |
| [`tests/module/board/claim/claim/test_release.py`](../../../tests/module/board/claim/claim/test_release.py) | Added | [1-54](../../../tests/module/board/claim/claim/test_release.py#L1) | +54 | −0 |
| [`tests/module/board/claim/claim/test_release_idle.py`](../../../tests/module/board/claim/claim/test_release_idle.py) | Added | [1-87](../../../tests/module/board/claim/claim/test_release_idle.py#L1) | +87 | −0 |
| [`tests/module/board/claim/claim/test_take.py`](../../../tests/module/board/claim/claim/test_take.py) | Added | [1-270](../../../tests/module/board/claim/claim/test_take.py#L1) | +270 | −0 |
| [`tests/module/board/claim/conflict/test_conflict.py`](../../../tests/module/board/claim/conflict/test_conflict.py) | Added | [1-142](../../../tests/module/board/claim/conflict/test_conflict.py#L1) | +142 | −0 |
| [`tests/module/board/claim/conftest.py`](../../../tests/module/board/claim/conftest.py) | Added | [1-12](../../../tests/module/board/claim/conftest.py#L1) | +12 | −0 |
| [`tests/module/board/claim/exception/test_claim_errors.py`](../../../tests/module/board/claim/exception/test_claim_errors.py) | Added | [1-70](../../../tests/module/board/claim/exception/test_claim_errors.py#L1) | +70 | −0 |
| [`tests/module/board/claim/file/test_file.py`](../../../tests/module/board/claim/file/test_file.py) | Added | [1-93](../../../tests/module/board/claim/file/test_file.py#L1) | +93 | −0 |
| [`tests/module/board/claim/idle/test_idle.py`](../../../tests/module/board/claim/idle/test_idle.py) | Added | [1-83](../../../tests/module/board/claim/idle/test_idle.py#L1) | +83 | −0 |
| [`tests/module/board/claim/item/test_item.py`](../../../tests/module/board/claim/item/test_item.py) | Added | [1-186](../../../tests/module/board/claim/item/test_item.py#L1) | +186 | −0 |
| [`tests/module/board/claim/person/test_person.py`](../../../tests/module/board/claim/person/test_person.py) | Added | [1-121](../../../tests/module/board/claim/person/test_person.py#L1) | +121 | −0 |
| [`tests/module/board/claim/stand_in_tool.py`](../../../tests/module/board/claim/stand_in_tool.py) | Added | [1-413](../../../tests/module/board/claim/stand_in_tool.py#L1) | +413 | −0 |
| **85 files** | | | **+6108** | **−370** |
<!-- /changes -->

- [`src/hscaffold/command/claim.py`](../../../src/hscaffold/command/claim.py), [`hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) and [`README.md`](../../../src/hscaffold/command/README.md): the new `claim` group (`take`, `handover`, `release`, `idle`) and its registration.
- [`src/hscaffold/module/board/claim/claim.py`](../../../src/hscaffold/module/board/claim/claim.py): the flow, with `_holder` at lines [`135-186`](../../../src/hscaffold/module/board/claim/claim.py#L135-L186).
- [`src/hscaffold/module/board/claim/`](../../../src/hscaffold/module/board/claim/claim.py): the helpers of the flow: [`item/item.py`](../../../src/hscaffold/module/board/claim/item/item.py), [`file/file.py`](../../../src/hscaffold/module/board/claim/file/file.py), [`idle/idle.py`](../../../src/hscaffold/module/board/claim/idle/idle.py), [`person/person.py`](../../../src/hscaffold/module/board/claim/person/person.py), [`conflict/conflict.py`](../../../src/hscaffold/module/board/claim/conflict/conflict.py) and [`exception/claim_errors.py`](../../../src/hscaffold/module/board/claim/exception/claim_errors.py). The board [`README.md`](../../../src/hscaffold/module/board/README.md) describes the flow.
- [`src/hscaffold/model/module/board/claim/`](../../../src/hscaffold/model/module/board/claim/enums.py): the models [`ClaimRecord`](../../../src/hscaffold/model/module/board/claim/record/record.py), [`ClaimRegister`](../../../src/hscaffold/model/module/board/claim/register/register.py) and [`ClaimConflict`](../../../src/hscaffold/model/module/board/claim/conflict/conflict.py), their exceptions and the enums `ClaimReleaseReason` and `ClaimVerification`. The model [`README.md`](../../../src/hscaffold/model/module/board/README.md) is updated.
- [`src/hscaffold/extension/adapter/pm/`](../../../src/hscaffold/extension/adapter/pm/tool.py): the interface, the [`assignee.py`](../../../src/hscaffold/extension/adapter/pm/assignee.py) base, one `assignee/` folder for each of GitHub, Jira and GitLab, their [`github.py`](../../../src/hscaffold/extension/adapter/pm/github/github.py), [`jira.py`](../../../src/hscaffold/extension/adapter/pm/jira/jira.py) and [`gitlab.py`](../../../src/hscaffold/extension/adapter/pm/gitlab/gitlab.py), the READMEs and [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md).
- [`src/hscaffold/core/config/people/people.py`](../../../src/hscaffold/core/config/people/people.py), [`file.py`](../../../src/hscaffold/core/config/file.py) and [`team.py`](../../../src/hscaffold/module/lifecycle/doctor/team/team.py): the `People` classes of the account and line folders are merged into one `People` class, and their callers follow. The old account and line files are deleted.
- [`tests/`](../../../tests/command/claim/test_claim.py): tests for the command, the flow (take, hand over, release, idle release), the helpers, the models, the three adapters' assignees and the merged `People`.

## 🧪 How to test it

```bash
uv run pytest tests/command/claim tests/module/board/claim tests/model/module/board/claim tests/extension/adapter/pm/assignee tests/core/config/people -n 2
uv run ruff check src tests
uv run mypy src
```

They run the claim, conflict, hand-over, release and idle flows against stand-in tools, and the three adapters' assignee reads.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): 30653 passed, 39 skipped.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [Mypy](tests-evidences/mypy.txt): clean.
- [Onto develop](tests-evidences/onto-develop.txt): the ticket's changes merge onto `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).
- [Verdict](tests-evidences/verdict.json): passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`claim.py`](../../../src/hscaffold/module/board/claim/claim.py), [`command/claim.py`](../../../src/hscaffold/command/claim.py) | The idle time is always `TicketClaim.IDLE_DAYS` (7). Nothing reads `team.claim-idle-days`. Add the key once BR-F9-07 is confirmed. |
| [`command/claim.py`](../../../src/hscaffold/command/claim.py) | `TAKE_OVER_HELP` says "once the person confirms", but `--take-over` acts at once. Remove those words or add the confirmation D44 describes. |
| [`assignee.py`](../../../src/hscaffold/extension/adapter/pm/assignee.py) | GitLab's `assign` compared holder and account without regard to case. `ItemAssignee.check` compares exactly. Restore the case-insensitive comparison for GitLab, for example in an override of `GitLabAssignee`. |
| [`item/item.py`](../../../src/hscaffold/module/board/claim/item/item.py) | `ClaimItem.read` calls `read_item` and then `tool.assignee`, which reads again: two API calls. Read the assignee from the item already read. A degraded `read_item` also raises `SEClaimNoAssignee`, a misleading message. |
| [`claim.py`](../../../src/hscaffold/module/board/claim/claim.py) | `release_idle` stops at the first claim whose item is missing or whose tool fails. Report it and go on. |
| [`jira/jira.py`](../../../src/hscaffold/extension/adapter/pm/jira/jira.py) | `JiraAssignee` is created inside `assign()`. GitHub and GitLab keep theirs as `self.assignees` in `__init__`: do the same. |
| [`tests/command/claim/stand_in_tool.py`](../../../tests/command/claim/stand_in_tool.py), [`tests/module/board/claim/stand_in_tool.py`](../../../tests/module/board/claim/stand_in_tool.py) | Two copies of the same `ProjectToolAdapter` stand-in. Share one. |
| [`claim.py`](../../../src/hscaffold/module/board/claim/claim.py), [`item/item.py`](../../../src/hscaffold/module/board/claim/item/item.py) | `_account_matches` ([`claim.py:135-150`](../../../src/hscaffold/module/board/claim/claim.py#L135-L150)) calls `account_of` ([`item.py:116`](../../../src/hscaffold/module/board/claim/item/item.py#L116)), which logs at ERROR before raising, so a person with no tool account writes an ERROR line though the claim works. Add a non-raising lookup logged at DEBUG. |
| [`claim.py`](../../../src/hscaffold/module/board/claim/claim.py) | With no local `ClaimRecord`, the usual case for a second person, `_holder` calls `find_account` once per active person. Fine for a small team. For a large one, cache the accounts for a run or stop at the first match. |
| [`test_take.py`](../../../tests/module/board/claim/claim/test_take.py) | The opaque-id conflict test checks `"ana" in out`, which could match another word. Assert the conflict line that names the holder's person id, as S-F9-02 lays it out. |
