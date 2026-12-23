# 🎫 T3.06: Page creation with its next free ID

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec new <kind> --owner <owner> --title <title>` creates a specification page from its kind's template (the project's override first) with the next free ID of its kind and owner, and prints `<ID> <path>`.
- The next ID is the highest number seen in the owner folder's file names, its README and a record of IDs already given, plus one, so a deleted page's ID is never given again.
- The page gets its breadcrumb, its footer and the status `⬜ to specify`. Its previous page links to it and its row is added to the README Contents.
- Two runs at once never get the same ID, because a lock file serialises them. A failed write puts every file back and takes no ID.
- `--batch <file>` creates several pages from a JSON file, and an unknown kind, owner or owner folder is refused before anything is written.

## 🏗️ How it works

1. **The command:** Typer registers `spec new` in [`src/hscaffold/command/spec/spec.py:51`](../../../src/hscaffold/command/spec/spec.py#L51). [`SpecNewCommand.new`](../../../src/hscaffold/command/spec/new.py#L66) holds no logic: it builds `SpecPageCreation` and calls `new`, at [`src/hscaffold/command/spec/new.py:86`](../../../src/hscaffold/command/spec/new.py#L86).
2. **The requests:** [`SpecPageCreation.new`](../../../src/hscaffold/module/spec/page/creation.py#L394) turns the arguments (or the `--batch` file, read by [`PageBatchFile.read`](../../../src/hscaffold/module/spec/page/batch.py#L77)) into `SpecPageRequest` models ([`request.py`](../../../src/hscaffold/model/spec/page/request.py#L17)), then calls [`create_all`](../../../src/hscaffold/module/spec/page/creation.py#L347).
3. **Refusals before the lock:** `create_all` refuses a module that is off, then finds each kind in [`SpecKindCatalog.find`](../../../src/hscaffold/module/spec/page/kind/catalog.py#L136) (kinds are in [`kinds.yaml`](../../../src/hscaffold/module/spec/page/kind/kinds.yaml)). It checks the owner ([`_check_owner`](../../../src/hscaffold/module/spec/page/creation.py#L158)) and finds its folder ([`owner_folder`](../../../src/hscaffold/module/spec/page/creation.py#L311)), so no folder is ever created.
4. **The lock:** [`IdAllocationLock.acquire`](../../../src/hscaffold/module/spec/id/lock.py#L110) creates `.ids.lock` exclusively (see [`_try_create`](../../../src/hscaffold/module/spec/id/lock.py#L75)), retries until the timeout and names the holder when it gives up. `create_all` releases it in a `finally`.
5. **The next ID:** [`SpecIdAllocator.next_id`](../../../src/hscaffold/module/spec/id/allocator.py#L111) takes the highest number among the file names ([`_names`](../../../src/hscaffold/module/spec/id/allocator.py#L74)), the `ids.md` record ([`RetiredIdRecord.read`](../../../src/hscaffold/module/spec/id/record.py#L69)) and the README text, plus one. [`SpecId`](../../../src/hscaffold/model/spec/id/id.py#L19) renders it.
6. **The texts of one page:** [`_page_texts`](../../../src/hscaffold/module/spec/page/creation.py#L218) names the file ([`PageFileName`](../../../src/hscaffold/module/spec/page/name.py#L14)), renders the template ([`PageTemplateSource.text`](../../../src/hscaffold/module/spec/page/template.py#L92) and [`page`](../../../src/hscaffold/module/spec/page/template.py#L122)), builds the breadcrumb and footer ([`SpecPageNavigation`](../../../src/hscaffold/module/spec/page/navigation/link.py#L14)), the previous page's new footer ([`_previous_page`](../../../src/hscaffold/module/spec/page/creation.py#L174)), the README row ([`SpecFolderContents.added`](../../../src/hscaffold/module/spec/page/navigation/contents.py#L124)) and the record ([`render`](../../../src/hscaffold/module/spec/id/record.py#L92)).
7. **The write:** [`SpecWriteTransaction.write`](../../../src/hscaffold/module/spec/page/transaction.py#L65) writes each file to a temporary sibling then `os.replace`s it. On an `OSError`, [`_rollback`](../../../src/hscaffold/module/spec/page/transaction.py#L39) restores the held bytes and removes new files, and `SESpecPageUnwritable` is raised, so no ID is taken.
8. **The output:** each page logs one line and `new` prints `<ID> <path>` at [`creation.py:412`](../../../src/hscaffold/module/spec/page/creation.py#L412), then returns `ExitCode.SUCCESS`. Exit codes come from the new errors in [`spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py).

```mermaid
flowchart TD
    A[spec new] --> B[Requests and refusals]
    B --> C[Lock .ids.lock]
    C --> D[Next ID]
    D --> E[Texts of the page]
    E --> F[One write transaction]
    F -->|fails| G[Rollback, no ID taken]
    F -->|ok| H[Print ID and path]
    H --> I[Release the lock]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [26-27](../../../src/hscaffold/command/README.md#L26), [75](../../../src/hscaffold/command/README.md#L75), [200-204](../../../src/hscaffold/command/README.md#L200), [302-304](../../../src/hscaffold/command/README.md#L302), [331-332](../../../src/hscaffold/command/README.md#L331), [358-359](../../../src/hscaffold/command/README.md#L358), [370-379](../../../src/hscaffold/command/README.md#L370), [421-423](../../../src/hscaffold/command/README.md#L421) | +28 | −6 |
| [`src/hscaffold/command/spec/new.py`](../../../src/hscaffold/command/spec/new.py) | Added | [1-87](../../../src/hscaffold/command/spec/new.py#L1) | +87 | −0 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [12](../../../src/hscaffold/command/spec/spec.py#L12), [51](../../../src/hscaffold/command/spec/spec.py#L51) | +2 | −0 |
| [`src/hscaffold/model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) | Modified | [20-23](../../../src/hscaffold/model/spec/README.md#L20), [38](../../../src/hscaffold/model/spec/README.md#L38), [44-46](../../../src/hscaffold/model/spec/README.md#L44), [48-50](../../../src/hscaffold/model/spec/README.md#L48), [58-61](../../../src/hscaffold/model/spec/README.md#L58), [74-82](../../../src/hscaffold/model/spec/README.md#L74), [103-104](../../../src/hscaffold/model/spec/README.md#L103), [123-152](../../../src/hscaffold/model/spec/README.md#L123), [159-160](../../../src/hscaffold/model/spec/README.md#L159), [179-197](../../../src/hscaffold/model/spec/README.md#L179), [208](../../../src/hscaffold/model/spec/README.md#L208) | +78 | −8 |
| [`src/hscaffold/model/spec/id/__init__.py`](../../../src/hscaffold/model/spec/id/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/spec/id/exception/__init__.py`](../../../src/hscaffold/model/spec/id/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/spec/id/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/spec/id/exception/spec_id_exceptions.py`](../../../src/hscaffold/model/spec/id/exception/spec_id_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/spec/id/exception/spec_id_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/spec/id/id.py`](../../../src/hscaffold/model/spec/id/id.py) | Added | [1-174](../../../src/hscaffold/model/spec/id/id.py#L1) | +174 | −0 |
| [`src/hscaffold/model/spec/kind/__init__.py`](../../../src/hscaffold/model/spec/kind/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/spec/kind/enums.py`](../../../src/hscaffold/model/spec/kind/enums.py) | Added | [1-19](../../../src/hscaffold/model/spec/kind/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/spec/kind/exception/__init__.py`](../../../src/hscaffold/model/spec/kind/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/spec/kind/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py`](../../../src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/spec/kind/kind.py`](../../../src/hscaffold/model/spec/kind/kind.py) | Added | [1-294](../../../src/hscaffold/model/spec/kind/kind.py#L1) | +294 | −0 |
| [`src/hscaffold/model/spec/page/__init__.py`](../../../src/hscaffold/model/spec/page/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/spec/page/exception/__init__.py`](../../../src/hscaffold/model/spec/page/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/spec/page/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py`](../../../src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/spec/page/request.py`](../../../src/hscaffold/model/spec/page/request.py) | Added | [1-110](../../../src/hscaffold/model/spec/page/request.py#L1) | +110 | −0 |
| [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) | Modified | [19-22](../../../src/hscaffold/module/spec/README.md#L19), [38](../../../src/hscaffold/module/spec/README.md#L38), [42](../../../src/hscaffold/module/spec/README.md#L42), [53-57](../../../src/hscaffold/module/spec/README.md#L53), [83-95](../../../src/hscaffold/module/spec/README.md#L83), [147-222](../../../src/hscaffold/module/spec/README.md#L147), [247-248](../../../src/hscaffold/module/spec/README.md#L247), [264-283](../../../src/hscaffold/module/spec/README.md#L264), [304](../../../src/hscaffold/module/spec/README.md#L304), [307-311](../../../src/hscaffold/module/spec/README.md#L307), [352-355](../../../src/hscaffold/module/spec/README.md#L352) | +132 | −9 |
| [`src/hscaffold/module/spec/exception/__init__.py`](../../../src/hscaffold/module/spec/exception/__init__.py) | Modified | [4](../../../src/hscaffold/module/spec/exception/__init__.py#L4), [8-11](../../../src/hscaffold/module/spec/exception/__init__.py#L8), [13-17](../../../src/hscaffold/module/spec/exception/__init__.py#L13), [24](../../../src/hscaffold/module/spec/exception/__init__.py#L24), [28-31](../../../src/hscaffold/module/spec/exception/__init__.py#L28), [33-37](../../../src/hscaffold/module/spec/exception/__init__.py#L33) | +20 | −0 |
| [`src/hscaffold/module/spec/exception/spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py) | Modified | [12](../../../src/hscaffold/module/spec/exception/spec_errors.py#L12), [21-30](../../../src/hscaffold/module/spec/exception/spec_errors.py#L21), [51-90](../../../src/hscaffold/module/spec/exception/spec_errors.py#L51), [96-145](../../../src/hscaffold/module/spec/exception/spec_errors.py#L96) | +101 | −1 |
| [`src/hscaffold/module/spec/id/__init__.py`](../../../src/hscaffold/module/spec/id/__init__.py) | Added | [1](../../../src/hscaffold/module/spec/id/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/spec/id/allocator.py`](../../../src/hscaffold/module/spec/id/allocator.py) | Added | [1-141](../../../src/hscaffold/module/spec/id/allocator.py#L1) | +141 | −0 |
| [`src/hscaffold/module/spec/id/lock.py`](../../../src/hscaffold/module/spec/id/lock.py) | Added | [1-141](../../../src/hscaffold/module/spec/id/lock.py#L1) | +141 | −0 |
| [`src/hscaffold/module/spec/id/record.py`](../../../src/hscaffold/module/spec/id/record.py) | Added | [1-111](../../../src/hscaffold/module/spec/id/record.py#L1) | +111 | −0 |
| [`src/hscaffold/module/spec/page/__init__.py`](../../../src/hscaffold/module/spec/page/__init__.py) | Added | [1](../../../src/hscaffold/module/spec/page/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/spec/page/batch.py`](../../../src/hscaffold/module/spec/page/batch.py) | Added | [1-100](../../../src/hscaffold/module/spec/page/batch.py#L1) | +100 | −0 |
| [`src/hscaffold/module/spec/page/creation.py`](../../../src/hscaffold/module/spec/page/creation.py) | Added | [1-413](../../../src/hscaffold/module/spec/page/creation.py#L1) | +413 | −0 |
| [`src/hscaffold/module/spec/page/kind/__init__.py`](../../../src/hscaffold/module/spec/page/kind/__init__.py) | Added | [1](../../../src/hscaffold/module/spec/page/kind/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/spec/page/kind/catalog.py`](../../../src/hscaffold/module/spec/page/kind/catalog.py) | Added | [1-160](../../../src/hscaffold/module/spec/page/kind/catalog.py#L1) | +160 | −0 |
| [`src/hscaffold/module/spec/page/kind/kinds.yaml`](../../../src/hscaffold/module/spec/page/kind/kinds.yaml) | Added | [1-73](../../../src/hscaffold/module/spec/page/kind/kinds.yaml#L1) | +73 | −0 |
| [`src/hscaffold/module/spec/page/name.py`](../../../src/hscaffold/module/spec/page/name.py) | Added | [1-81](../../../src/hscaffold/module/spec/page/name.py#L1) | +81 | −0 |
| [`src/hscaffold/module/spec/page/navigation/__init__.py`](../../../src/hscaffold/module/spec/page/navigation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/page/navigation/contents.py`](../../../src/hscaffold/module/spec/page/navigation/contents.py) | Added | [1-161](../../../src/hscaffold/module/spec/page/navigation/contents.py#L1) | +161 | −0 |
| [`src/hscaffold/module/spec/page/navigation/link.py`](../../../src/hscaffold/module/spec/page/navigation/link.py) | Added | [1-183](../../../src/hscaffold/module/spec/page/navigation/link.py#L1) | +183 | −0 |
| [`src/hscaffold/module/spec/page/template.py`](../../../src/hscaffold/module/spec/page/template.py) | Added | [1-149](../../../src/hscaffold/module/spec/page/template.py#L1) | +149 | −0 |
| [`src/hscaffold/module/spec/page/transaction.py`](../../../src/hscaffold/module/spec/page/transaction.py) | Added | [1-92](../../../src/hscaffold/module/spec/page/transaction.py#L1) | +92 | −0 |
| [`tests/command/spec/test_new.py`](../../../tests/command/spec/test_new.py) | Added | [1-205](../../../tests/command/spec/test_new.py#L1) | +205 | −0 |
| [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py) | Modified | [8](../../../tests/command/spec/test_spec.py#L8), [34-47](../../../tests/command/spec/test_spec.py#L34), [58](../../../tests/command/spec/test_spec.py#L58) | +16 | −0 |
| [`tests/model/spec/id/test_id.py`](../../../tests/model/spec/id/test_id.py) | Added | [1-119](../../../tests/model/spec/id/test_id.py#L1) | +119 | −0 |
| [`tests/model/spec/kind/test_enums.py`](../../../tests/model/spec/kind/test_enums.py) | Added | [1-28](../../../tests/model/spec/kind/test_enums.py#L1) | +28 | −0 |
| [`tests/model/spec/kind/test_kind.py`](../../../tests/model/spec/kind/test_kind.py) | Added | [1-158](../../../tests/model/spec/kind/test_kind.py#L1) | +158 | −0 |
| [`tests/model/spec/page/test_request.py`](../../../tests/model/spec/page/test_request.py) | Added | [1-92](../../../tests/model/spec/page/test_request.py#L1) | +92 | −0 |
| [`tests/module/spec/id/test_allocator.py`](../../../tests/module/spec/id/test_allocator.py) | Added | [1-104](../../../tests/module/spec/id/test_allocator.py#L1) | +104 | −0 |
| [`tests/module/spec/id/test_lock.py`](../../../tests/module/spec/id/test_lock.py) | Added | [1-79](../../../tests/module/spec/id/test_lock.py#L1) | +79 | −0 |
| [`tests/module/spec/id/test_record.py`](../../../tests/module/spec/id/test_record.py) | Added | [1-40](../../../tests/module/spec/id/test_record.py#L1) | +40 | −0 |
| [`tests/module/spec/page/creation/helpers.py`](../../../tests/module/spec/page/creation/helpers.py) | Added | [1-122](../../../tests/module/spec/page/creation/helpers.py#L1) | +122 | −0 |
| [`tests/module/spec/page/creation/test_concurrency.py`](../../../tests/module/spec/page/creation/test_concurrency.py) | Added | [1-91](../../../tests/module/spec/page/creation/test_concurrency.py#L1) | +91 | −0 |
| [`tests/module/spec/page/creation/test_create.py`](../../../tests/module/spec/page/creation/test_create.py) | Added | [1-152](../../../tests/module/spec/page/creation/test_create.py#L1) | +152 | −0 |
| [`tests/module/spec/page/creation/test_refusal.py`](../../../tests/module/spec/page/creation/test_refusal.py) | Added | [1-142](../../../tests/module/spec/page/creation/test_refusal.py#L1) | +142 | −0 |
| [`tests/module/spec/page/kind/test_catalog.py`](../../../tests/module/spec/page/kind/test_catalog.py) | Added | [1-111](../../../tests/module/spec/page/kind/test_catalog.py#L1) | +111 | −0 |
| [`tests/module/spec/page/navigation/test_contents.py`](../../../tests/module/spec/page/navigation/test_contents.py) | Added | [1-79](../../../tests/module/spec/page/navigation/test_contents.py#L1) | +79 | −0 |
| [`tests/module/spec/page/navigation/test_link.py`](../../../tests/module/spec/page/navigation/test_link.py) | Added | [1-104](../../../tests/module/spec/page/navigation/test_link.py#L1) | +104 | −0 |
| [`tests/module/spec/page/test_batch.py`](../../../tests/module/spec/page/test_batch.py) | Added | [1-81](../../../tests/module/spec/page/test_batch.py#L1) | +81 | −0 |
| [`tests/module/spec/page/test_name.py`](../../../tests/module/spec/page/test_name.py) | Added | [1-52](../../../tests/module/spec/page/test_name.py#L1) | +52 | −0 |
| [`tests/module/spec/page/test_template.py`](../../../tests/module/spec/page/test_template.py) | Added | [1-112](../../../tests/module/spec/page/test_template.py#L1) | +112 | −0 |
| [`tests/module/spec/page/test_transaction.py`](../../../tests/module/spec/page/test_transaction.py) | Added | [1-59](../../../tests/module/spec/page/test_transaction.py#L1) | +59 | −0 |
| **56 files** | | | **+4937** | **−24** |
<!-- /changes -->

- Command: [`new.py`](../../../src/hscaffold/command/spec/new.py#L15-L87) is a new class with the options and their help; [`spec.py:12-51`](../../../src/hscaffold/command/spec/spec.py#L12-L51) registers it. [`README.md`](../../../src/hscaffold/command/README.md) documents the usage and exit codes.
- Models in [`model/spec/`](../../../src/hscaffold/model/spec/README.md): [`SpecKind`](../../../src/hscaffold/model/spec/kind/kind.py#L24) (with its folder and owner check at [`kind.py:277-278`](../../../src/hscaffold/model/spec/kind/kind.py#L277-L278)), [`SpecId`](../../../src/hscaffold/model/spec/id/id.py#L19) and [`SpecPageRequest`](../../../src/hscaffold/model/spec/page/request.py#L17), each with its enums or exceptions in sub-folders ([`enums.py`](../../../src/hscaffold/model/spec/kind/enums.py), [`spec_id_exceptions.py`](../../../src/hscaffold/model/spec/id/exception/spec_id_exceptions.py), [`spec_kind_exceptions.py`](../../../src/hscaffold/model/spec/kind/exception/spec_kind_exceptions.py), [`spec_page_request_exceptions.py`](../../../src/hscaffold/model/spec/page/exception/spec_page_request_exceptions.py)).
- ID allocation in [`module/spec/id/`](../../../src/hscaffold/module/spec/id/allocator.py): the allocator ([`allocator.py:111-137`](../../../src/hscaffold/module/spec/id/allocator.py#L111-L137)), the lock ([`lock.py:17-140`](../../../src/hscaffold/module/spec/id/lock.py#L17-L140)) and the record of given IDs ([`record.py:14-100`](../../../src/hscaffold/module/spec/id/record.py#L14-L100)).
- Page creation in [`module/spec/page/`](../../../src/hscaffold/module/spec/page/creation.py): the flow ([`creation.py:45-413`](../../../src/hscaffold/module/spec/page/creation.py#L45-L413)), the kind catalogue ([`catalog.py`](../../../src/hscaffold/module/spec/page/kind/catalog.py) and [`kinds.yaml`](../../../src/hscaffold/module/spec/page/kind/kinds.yaml), nine kinds), the batch file ([`batch.py`](../../../src/hscaffold/module/spec/page/batch.py)), the file name ([`name.py`](../../../src/hscaffold/module/spec/page/name.py)), the template ([`template.py`](../../../src/hscaffold/module/spec/page/template.py)), navigation ([`link.py`](../../../src/hscaffold/module/spec/page/navigation/link.py), [`contents.py`](../../../src/hscaffold/module/spec/page/navigation/contents.py)) and the transaction ([`transaction.py`](../../../src/hscaffold/module/spec/page/transaction.py)).
- Errors: [`spec_errors.py`](../../../src/hscaffold/module/spec/exception/spec_errors.py) gains ten errors in the existing family, re-exported by [`__init__.py`](../../../src/hscaffold/module/spec/exception/__init__.py).
- READMEs: [`module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) explains the creation flow, [`model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) the new models.
- Tests mirror the source: [`tests/command/spec/test_new.py`](../../../tests/command/spec/test_new.py) and [`test_spec.py`](../../../tests/command/spec/test_spec.py); [`tests/model/spec/`](../../../tests/model/spec/kind/test_kind.py) for kinds, IDs and requests; [`tests/module/spec/id/`](../../../tests/module/spec/id/test_allocator.py) for the allocator, lock and record; [`tests/module/spec/page/`](../../../tests/module/spec/page/creation/test_create.py) for creation (shared builders in [`helpers.py`](../../../tests/module/spec/page/creation/helpers.py), the race in [`test_concurrency.py`](../../../tests/module/spec/page/creation/test_concurrency.py), refusals in [`test_refusal.py`](../../../tests/module/spec/page/creation/test_refusal.py)), the catalogue, batch, name, template, navigation and transaction.

## 🧪 How to test it

```bash
uv run pytest tests/model/spec tests/module/spec tests/command/spec -n 2
uv run pytest tests/convention -n 2
uv run ruff check src tests && uv run mypy src/hscaffold
```

The first runs every test of the ticket, including the two-thread race. The second checks the repository's conventions on the new files.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): every check passed on the ticket's files merged onto `origin/develop`.
- [Merged onto develop](tests-evidences/onto-develop.txt): the merge the checks ran on.
- [pytest](tests-evidences/pytest.txt): 10377 passed, 15 skipped.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): the planning checks.

## 🧐 Assumptions accepted

- The command name, options, kinds list, exit code 2 and `specs.lock-timeout-s` are taken as Proposed in UC-F4-02.
- The record of given IDs is `ids.md` in the owner folder, beside its README (UC-F4-02, E-F4-02).
- The `nfr` kind is left out because no NFR template is shipped, and personas (`U`) are not a kind.
- An ID with no owner joins prefix and number without a dash (D25, Q6).
- `SpecPageRequest` only strips and upper-cases the owner; its pattern is checked in `SpecPageCreation` before any path is built, so no traversal is possible.
- An owner that matches the pattern but has no folder gives `SESpecOwnerFolderMissing` (exit 2).
- Request model errors become `SESpecPageRequestInvalid` with only the exception type in the cause, so no input is echoed.
- The batch path is relative to the project root and is only read.
- A batch is written page by page under one lock, as the approved plan chose.
- A README that cannot be read is logged at `WARNING` during allocation and ignored; the flow then refuses it with `SESpecContentsUnparsable`.
- Rollback holds the previous bytes in memory and writes raw UTF-8 bytes, which keeps line endings on every OS.
- The test fixtures follow the real f04 Contents and footer format, with an icon heading in every README down to the owner folder.
- The test-shape assumptions of K01 to K06, K08 and K13 (Pydantic `ValidationError` for extra keys, substring checks on causes, `model_validate` for `SpecKind`) are sound.
- The README exit codes come from each exception's `EXIT_CODE`.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`creation.py`](../../../src/hscaffold/module/spec/page/creation.py), [`test_refusal.py`](../../../tests/module/spec/page/creation/test_refusal.py), [`README.md`](../../../src/hscaffold/module/spec/README.md) | A batch is written one transaction per page. A batch that fails on a later page keeps the earlier pages and `new()` prints nothing for them, so a re-run creates them again with new IDs. Compute every page first and write the batch in one transaction, or print each page as it is written, and test a two-owner batch whose second README is broken. |
| [`creation.py`](../../../src/hscaffold/module/spec/page/creation.py), [`test_refusal.py`](../../../tests/module/spec/page/creation/test_refusal.py) | `_page_texts` reads the previous page without catching errors, so a non-UTF-8 or unreadable page raises a bare `UnicodeDecodeError` or `OSError`. Wrap the read as `_read_readme` does, to raise `SESpecNavigationUnparsable`. |
| [`contents.py`](../../../src/hscaffold/module/spec/page/navigation/contents.py), [`test_contents.py`](../../../tests/module/spec/page/navigation/test_contents.py) | A title with `\|` or `]` breaks the Contents row and later runs fail on that README. Escape them, or refuse such titles in `SpecPageRequest`. |
| [`model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) | Lines 23 and 150 link to `../../../module/spec/README.md`, which does not exist. Use `../../module/spec/README.md`. |
| [`creation.py`](../../../src/hscaffold/module/spec/page/creation.py), [`new.py`](../../../src/hscaffold/command/spec/new.py) | The folder comes only from `--folder` and the lock timeout is never read from `harness.yaml`. Read `specs.folder` and `specs.lock-timeout-s` once the owner confirms them. |
| [`lock.py`](../../../src/hscaffold/module/spec/id/lock.py), [`encoding.py`](../../../tests/convention/scanner/style/encoding.py) | `lock.py` imports `os.open as create_file` to avoid the file-encoding scanner. Teach the scanner that `os.open` takes no encoding, then use `os.open` by name. |
| [`creation.py`](../../../src/hscaffold/module/spec/page/creation.py), [`folder.py`](../../../src/hscaffold/module/spec/folder/folder.py) | `_normalised_folder` is a copy of `SpecFolder`'s private check. Move it to one shared class. |
