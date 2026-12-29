# 🎫 T9.35: The read-only `hscaffold` MCP server

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold mcp serve` serves four read-only tools over MCP on standard input and output: `board-show`, `ticket-status`, `progress-report` and `doctor`.
- An AI coding tool can ask where the project stands without running a command and parsing its text.
- Text written outside the engine (titles, assignees, progress lines, check details) comes back in a separate `untrusted` list.
- The MCP library is an optional extra. Without it the command stops with one message that names it, and `hscaffold doctor` reports the lack.
- A new tool is a catalogue entry plus a tool class, with a read operation of its own.

## 🏗️ How it works

1. **Registration:** the root command adds the `mcp` group, in [`src/hscaffold/command/hscaffold.py:139`](../../../src/hscaffold/command/hscaffold.py#L139).
2. **Command:** `serve` builds the server through its factory and runs it with `asyncio.run`, in [`src/hscaffold/command/mcp/mcp.py:76-89`](../../../src/hscaffold/command/mcp/mcp.py#L76-L89). The class holds no logic.
3. **Catalogue:** the factory reads the `mcp` section of the configuration ([`src/hscaffold/conf/app.yaml:8367-8430`](../../../src/hscaffold/conf/app.yaml#L8367-L8430)) through [`src/hscaffold/module/mcp/catalog/catalog.py:43-68`](../../../src/hscaffold/module/mcp/catalog/catalog.py#L43-L68). A refused section raises `SEMcpCatalogUnreadable`.
4. **Model checks:** each entry is validated ([`src/hscaffold/model/module/mcp/catalog/entry/entry.py:59-187`](../../../src/hscaffold/model/module/mcp/catalog/entry/entry.py#L59-L187)), its operation must be one of the four read operations ([`src/hscaffold/model/module/mcp/catalog/entry/enums.py:7-21`](../../../src/hscaffold/model/module/mcp/catalog/entry/enums.py#L7-L21)), and two entries may not share a name ([`src/hscaffold/model/module/mcp/catalog/catalog.py:60-78`](../../../src/hscaffold/model/module/mcp/catalog/catalog.py#L60-L78)).
5. **Factory:** it builds the four tools and the dispatch, and returns a new server, in [`src/hscaffold/module/mcp/server/factory/factory.py:66-83`](../../../src/hscaffold/module/mcp/server/factory/factory.py#L66-L83).
6. **Library:** `initialize` requires the optional library and loads its three modules through `importlib`, in [`src/hscaffold/module/mcp/server/server.py:159-169`](../../../src/hscaffold/module/mcp/server/server.py#L159-L169) and [`src/hscaffold/module/mcp/library/library.py:78-97`](../../../src/hscaffold/module/mcp/library/library.py#L78-L97).
7. **Serving:** `run` opens the standard input and output transport and registers `tools/list` and `tools/call`, with the library's argument validation turned off, in [`src/hscaffold/module/mcp/server/server.py:171-188`](../../../src/hscaffold/module/mcp/server/server.py#L171-L188).
8. **Listing:** the dispatch describes each catalogue entry and checks that a tool matches it ([`src/hscaffold/module/mcp/dispatch/dispatch.py:85-110`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L85-L110)). The server marks each as read-only, not destructive, idempotent and closed-world ([`src/hscaffold/module/mcp/server/server.py:90-112`](../../../src/hscaffold/module/mcp/server/server.py#L90-L112)).
9. **Dispatch:** a call finds the entry by name, validates the arguments against `McpToolArguments`, and awaits the matching tool, in [`src/hscaffold/module/mcp/dispatch/dispatch.py:112-142`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L112-L142). The ticket and phase must match their pattern ([`src/hscaffold/model/module/mcp/argument/argument.py:46-66`](../../../src/hscaffold/model/module/mcp/argument/argument.py#L46-L66)), so a client can give no path.
10. **Tools:** each one only calls an existing module:
    - `board-show` reads the board screen with no sync, printing only on standard error, in [`src/hscaffold/module/mcp/tool/board/board.py:55-79`](../../../src/hscaffold/module/mcp/tool/board/board.py#L55-L79) and [`src/hscaffold/module/mcp/tool/board/board.py:47-49`](../../../src/hscaffold/module/mcp/tool/board/board.py#L47-L49).
    - `ticket-status` takes the ticket's line out of that screen, in [`src/hscaffold/module/mcp/tool/ticket/ticket.py:50-73`](../../../src/hscaffold/module/mcp/tool/ticket/ticket.py#L50-L73).
    - `progress-report` reads the assumptions, events and follow-ups of the ticket's progress file, in [`src/hscaffold/module/mcp/tool/progress/progress.py:50-83`](../../../src/hscaffold/module/mcp/tool/progress/progress.py#L50-L83).
    - `doctor` calls `diagnose`, which records nobody, in [`src/hscaffold/module/mcp/tool/doctor/doctor.py:63-82`](../../../src/hscaffold/module/mcp/tool/doctor/doctor.py#L63-L82).
11. **Answer:** the builder dumps the output model, moves each non-empty string at an `untrusted` path into the untrusted list (leaving `null`), then masks every string and key, in [`src/hscaffold/module/mcp/answer/answer.py:187-204`](../../../src/hscaffold/module/mcp/answer/answer.py#L187-L204).
12. **Reply:** the server sends the answer both as one JSON text and as structured content. An MCP error becomes a result with `isError`, and the server goes on, in [`src/hscaffold/module/mcp/server/server.py:128-153`](../../../src/hscaffold/module/mcp/server/server.py#L128-L153).
13. **Shutdown:** when standard input closes, `run` returns and `close` drops the loaded modules, in [`src/hscaffold/module/mcp/server/server.py:190-195`](../../../src/hscaffold/module/mcp/server/server.py#L190-L195).
14. **Doctor line:** apart from the server, `hscaffold doctor` adds one `info` line when the library is not installed, except in a drift-only run, in [`src/hscaffold/module/lifecycle/doctor/doctor.py:382-404`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L382-L404) and [`src/hscaffold/module/lifecycle/doctor/doctor.py:582-583`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L582-L583).

```mermaid
sequenceDiagram
    participant C as AI coding tool
    participant S as McpServer
    participant D as McpDispatch
    participant T as McpTool
    participant B as McpAnswerBuilder
    C->>S: tools/call (name, arguments)
    S->>D: call(name, arguments)
    D->>D: find the entry, validate the arguments
    D->>T: answer(arguments)
    T-->>D: output model
    D->>B: build(entry, output)
    B-->>D: McpAnswer
    D-->>S: McpAnswer
    S-->>C: text and structured content
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`README.md`](../../../README.md) | Modified | [61-63](../../../README.md#L61), [84-86](../../../README.md#L84), [109-119](../../../README.md#L109), [181-183](../../../README.md#L181), [222](../../../README.md#L222) | +21 | −0 |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Modified | [162-210](../../../docs/manual/f03-harness-lifecycle.md#L162) | +49 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [20-22](../../../pyproject.toml#L20), [72](../../../pyproject.toml#L72) | +4 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [19](../../../src/hscaffold/command/hscaffold.py#L19), [106-107](../../../src/hscaffold/command/hscaffold.py#L106), [139](../../../src/hscaffold/command/hscaffold.py#L139) | +4 | −2 |
| [`src/hscaffold/command/mcp/__init__.py`](../../../src/hscaffold/command/mcp/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/mcp/mcp.py`](../../../src/hscaffold/command/mcp/mcp.py) | Added | [1-89](../../../src/hscaffold/command/mcp/mcp.py#L1) | +89 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [429-445](../../../src/hscaffold/conf/README.md#L429) | +17 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8366-8430](../../../src/hscaffold/conf/app.yaml#L8366) | +65 | −0 |
| [`src/hscaffold/model/module/mcp/README.md`](../../../src/hscaffold/model/module/mcp/README.md) | Added | [1-165](../../../src/hscaffold/model/module/mcp/README.md#L1) | +165 | −0 |
| [`src/hscaffold/model/module/mcp/__init__.py`](../../../src/hscaffold/model/module/mcp/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/answer/__init__.py`](../../../src/hscaffold/model/module/mcp/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/answer/answer.py`](../../../src/hscaffold/model/module/mcp/answer/answer.py) | Added | [1-111](../../../src/hscaffold/model/module/mcp/answer/answer.py#L1) | +111 | −0 |
| [`src/hscaffold/model/module/mcp/answer/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/answer/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/mcp/answer/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/mcp/answer/exception/mcp_answer_exceptions.py`](../../../src/hscaffold/model/module/mcp/answer/exception/mcp_answer_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/mcp/answer/exception/mcp_answer_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/mcp/answer/text/__init__.py`](../../../src/hscaffold/model/module/mcp/answer/text/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/answer/text/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/answer/text/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/mcp/answer/text/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/mcp/answer/text/exception/mcp_untrusted_text_exceptions.py`](../../../src/hscaffold/model/module/mcp/answer/text/exception/mcp_untrusted_text_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/mcp/answer/text/exception/mcp_untrusted_text_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/mcp/answer/text/text.py`](../../../src/hscaffold/model/module/mcp/answer/text/text.py) | Added | [1-82](../../../src/hscaffold/model/module/mcp/answer/text/text.py#L1) | +82 | −0 |
| [`src/hscaffold/model/module/mcp/argument/__init__.py`](../../../src/hscaffold/model/module/mcp/argument/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/argument/argument.py`](../../../src/hscaffold/model/module/mcp/argument/argument.py) | Added | [1-110](../../../src/hscaffold/model/module/mcp/argument/argument.py#L1) | +110 | −0 |
| [`src/hscaffold/model/module/mcp/argument/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/argument/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/mcp/argument/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/mcp/argument/exception/mcp_tool_arguments_exceptions.py`](../../../src/hscaffold/model/module/mcp/argument/exception/mcp_tool_arguments_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/mcp/argument/exception/mcp_tool_arguments_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/__init__.py`](../../../src/hscaffold/model/module/mcp/catalog/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/catalog.py`](../../../src/hscaffold/model/module/mcp/catalog/catalog.py) | Added | [1-89](../../../src/hscaffold/model/module/mcp/catalog/catalog.py#L1) | +89 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/entry/__init__.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/entry/entry.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/entry.py) | Added | [1-187](../../../src/hscaffold/model/module/mcp/catalog/entry/entry.py#L1) | +187 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/entry/enums.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/enums.py) | Added | [1-21](../../../src/hscaffold/model/module/mcp/catalog/entry/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/entry/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/model/module/mcp/catalog/entry/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/entry/exception/mcp_tool_entry_exceptions.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/exception/mcp_tool_entry_exceptions.py) | Added | [1-31](../../../src/hscaffold/model/module/mcp/catalog/entry/exception/mcp_tool_entry_exceptions.py#L1) | +31 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/catalog/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/mcp/catalog/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/mcp/catalog/exception/mcp_catalog_exceptions.py`](../../../src/hscaffold/model/module/mcp/catalog/exception/mcp_catalog_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/mcp/catalog/exception/mcp_catalog_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/mcp/description/__init__.py`](../../../src/hscaffold/model/module/mcp/description/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/description/description.py`](../../../src/hscaffold/model/module/mcp/description/description.py) | Added | [1-144](../../../src/hscaffold/model/module/mcp/description/description.py#L1) | +144 | −0 |
| [`src/hscaffold/model/module/mcp/description/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/description/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/mcp/description/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/mcp/description/exception/mcp_tool_description_exceptions.py`](../../../src/hscaffold/model/module/mcp/description/exception/mcp_tool_description_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/mcp/description/exception/mcp_tool_description_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/mcp/progress/__init__.py`](../../../src/hscaffold/model/module/mcp/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/mcp/progress/exception/__init__.py`](../../../src/hscaffold/model/module/mcp/progress/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/mcp/progress/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/mcp/progress/exception/ticket_progress_exceptions.py`](../../../src/hscaffold/model/module/mcp/progress/exception/ticket_progress_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/mcp/progress/exception/ticket_progress_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/mcp/progress/progress.py`](../../../src/hscaffold/model/module/mcp/progress/progress.py) | Added | [1-136](../../../src/hscaffold/model/module/mcp/progress/progress.py#L1) | +136 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [306-309](../../../src/hscaffold/module/lifecycle/README.md#L306) | +4 | −0 |
| [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py) | Modified | [35](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L35), [58](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L58), [110](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L110), [124](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L124), [134](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L134), [382-404](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L382), [582-583](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L582) | +30 | −0 |
| [`src/hscaffold/module/mcp/README.md`](../../../src/hscaffold/module/mcp/README.md) | Added | [1-194](../../../src/hscaffold/module/mcp/README.md#L1) | +194 | −0 |
| [`src/hscaffold/module/mcp/__init__.py`](../../../src/hscaffold/module/mcp/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/answer/__init__.py`](../../../src/hscaffold/module/mcp/answer/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/answer/answer.py`](../../../src/hscaffold/module/mcp/answer/answer.py) | Added | [1-228](../../../src/hscaffold/module/mcp/answer/answer.py#L1) | +228 | −0 |
| [`src/hscaffold/module/mcp/catalog/__init__.py`](../../../src/hscaffold/module/mcp/catalog/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/catalog/catalog.py`](../../../src/hscaffold/module/mcp/catalog/catalog.py) | Added | [1-68](../../../src/hscaffold/module/mcp/catalog/catalog.py#L1) | +68 | −0 |
| [`src/hscaffold/module/mcp/dispatch/__init__.py`](../../../src/hscaffold/module/mcp/dispatch/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/dispatch/dispatch.py`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py) | Added | [1-142](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L1) | +142 | −0 |
| [`src/hscaffold/module/mcp/exception/__init__.py`](../../../src/hscaffold/module/mcp/exception/__init__.py) | Added | [1-27](../../../src/hscaffold/module/mcp/exception/__init__.py#L1) | +27 | −0 |
| [`src/hscaffold/module/mcp/exception/mcp_errors.py`](../../../src/hscaffold/module/mcp/exception/mcp_errors.py) | Added | [1-78](../../../src/hscaffold/module/mcp/exception/mcp_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/mcp/library/__init__.py`](../../../src/hscaffold/module/mcp/library/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/library/library.py`](../../../src/hscaffold/module/mcp/library/library.py) | Added | [1-97](../../../src/hscaffold/module/mcp/library/library.py#L1) | +97 | −0 |
| [`src/hscaffold/module/mcp/server/__init__.py`](../../../src/hscaffold/module/mcp/server/__init__.py) | Added | [1](../../../src/hscaffold/module/mcp/server/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/mcp/server/factory/__init__.py`](../../../src/hscaffold/module/mcp/server/factory/__init__.py) | Added | [1](../../../src/hscaffold/module/mcp/server/factory/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/mcp/server/factory/factory.py`](../../../src/hscaffold/module/mcp/server/factory/factory.py) | Added | [1-83](../../../src/hscaffold/module/mcp/server/factory/factory.py#L1) | +83 | −0 |
| [`src/hscaffold/module/mcp/server/server.py`](../../../src/hscaffold/module/mcp/server/server.py) | Added | [1-195](../../../src/hscaffold/module/mcp/server/server.py#L1) | +195 | −0 |
| [`src/hscaffold/module/mcp/tool/__init__.py`](../../../src/hscaffold/module/mcp/tool/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/tool/board/__init__.py`](../../../src/hscaffold/module/mcp/tool/board/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/tool/board/board.py`](../../../src/hscaffold/module/mcp/tool/board/board.py) | Added | [1-79](../../../src/hscaffold/module/mcp/tool/board/board.py#L1) | +79 | −0 |
| [`src/hscaffold/module/mcp/tool/doctor/__init__.py`](../../../src/hscaffold/module/mcp/tool/doctor/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/tool/doctor/doctor.py`](../../../src/hscaffold/module/mcp/tool/doctor/doctor.py) | Added | [1-82](../../../src/hscaffold/module/mcp/tool/doctor/doctor.py#L1) | +82 | −0 |
| [`src/hscaffold/module/mcp/tool/progress/__init__.py`](../../../src/hscaffold/module/mcp/tool/progress/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/tool/progress/progress.py`](../../../src/hscaffold/module/mcp/tool/progress/progress.py) | Added | [1-83](../../../src/hscaffold/module/mcp/tool/progress/progress.py#L1) | +83 | −0 |
| [`src/hscaffold/module/mcp/tool/ticket/__init__.py`](../../../src/hscaffold/module/mcp/tool/ticket/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/mcp/tool/ticket/ticket.py`](../../../src/hscaffold/module/mcp/tool/ticket/ticket.py) | Added | [1-73](../../../src/hscaffold/module/mcp/tool/ticket/ticket.py#L1) | +73 | −0 |
| [`src/hscaffold/module/mcp/tool/tool.py`](../../../src/hscaffold/module/mcp/tool/tool.py) | Added | [1-52](../../../src/hscaffold/module/mcp/tool/tool.py#L1) | +52 | −0 |
| [`tests/command/mcp/test_mcp.py`](../../../tests/command/mcp/test_mcp.py) | Added | [1-71](../../../tests/command/mcp/test_mcp.py#L1) | +71 | −0 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [23-26](../../../tests/contract/README.md#L23) | +4 | −1 |
| [`tests/contract/mcp/catalog/contract.py`](../../../tests/contract/mcp/catalog/contract.py) | Added | [1-142](../../../tests/contract/mcp/catalog/contract.py#L1) | +142 | −0 |
| [`tests/contract/mcp/catalog/test_catalog.py`](../../../tests/contract/mcp/catalog/test_catalog.py) | Added | [1-116](../../../tests/contract/mcp/catalog/test_catalog.py#L1) | +116 | −0 |
| [`tests/contract/mcp/server/client.py`](../../../tests/contract/mcp/server/client.py) | Added | [1-119](../../../tests/contract/mcp/server/client.py#L1) | +119 | −0 |
| [`tests/contract/mcp/server/conftest.py`](../../../tests/contract/mcp/server/conftest.py) | Added | [1-118](../../../tests/contract/mcp/server/conftest.py#L1) | +118 | −0 |
| [`tests/contract/mcp/server/fake/host.py`](../../../tests/contract/mcp/server/fake/host.py) | Added | [1-74](../../../tests/contract/mcp/server/fake/host.py#L1) | +74 | −0 |
| [`tests/contract/mcp/server/fake/lookup.py`](../../../tests/contract/mcp/server/fake/lookup.py) | Added | [1-33](../../../tests/contract/mcp/server/fake/lookup.py#L1) | +33 | −0 |
| [`tests/contract/mcp/server/fake/tool.py`](../../../tests/contract/mcp/server/fake/tool.py) | Added | [1-96](../../../tests/contract/mcp/server/fake/tool.py#L1) | +96 | −0 |
| [`tests/contract/mcp/server/test_read_only.py`](../../../tests/contract/mcp/server/test_read_only.py) | Added | [1-73](../../../tests/contract/mcp/server/test_read_only.py#L1) | +73 | −0 |
| [`tests/contract/mcp/server/test_stdio.py`](../../../tests/contract/mcp/server/test_stdio.py) | Added | [1-123](../../../tests/contract/mcp/server/test_stdio.py#L1) | +123 | −0 |
| [`tests/contract/mcp/server/test_untrusted.py`](../../../tests/contract/mcp/server/test_untrusted.py) | Added | [1-115](../../../tests/contract/mcp/server/test_untrusted.py#L1) | +115 | −0 |
| [`tests/model/module/mcp/answer/test_answer.py`](../../../tests/model/module/mcp/answer/test_answer.py) | Added | [1-88](../../../tests/model/module/mcp/answer/test_answer.py#L1) | +88 | −0 |
| [`tests/model/module/mcp/answer/text/test_text.py`](../../../tests/model/module/mcp/answer/text/test_text.py) | Added | [1-92](../../../tests/model/module/mcp/answer/text/test_text.py#L1) | +92 | −0 |
| [`tests/model/module/mcp/argument/test_argument.py`](../../../tests/model/module/mcp/argument/test_argument.py) | Added | [1-99](../../../tests/model/module/mcp/argument/test_argument.py#L1) | +99 | −0 |
| [`tests/model/module/mcp/catalog/entry/test_entry.py`](../../../tests/model/module/mcp/catalog/entry/test_entry.py) | Added | [1-201](../../../tests/model/module/mcp/catalog/entry/test_entry.py#L1) | +201 | −0 |
| [`tests/model/module/mcp/catalog/entry/test_enums.py`](../../../tests/model/module/mcp/catalog/entry/test_enums.py) | Added | [1-38](../../../tests/model/module/mcp/catalog/entry/test_enums.py#L1) | +38 | −0 |
| [`tests/model/module/mcp/catalog/test_catalog.py`](../../../tests/model/module/mcp/catalog/test_catalog.py) | Added | [1-114](../../../tests/model/module/mcp/catalog/test_catalog.py#L1) | +114 | −0 |
| [`tests/model/module/mcp/description/test_description.py`](../../../tests/model/module/mcp/description/test_description.py) | Added | [1-124](../../../tests/model/module/mcp/description/test_description.py#L1) | +124 | −0 |
| [`tests/model/module/mcp/progress/test_progress.py`](../../../tests/model/module/mcp/progress/test_progress.py) | Added | [1-112](../../../tests/model/module/mcp/progress/test_progress.py#L1) | +112 | −0 |
| [`tests/module/lifecycle/doctor/mcp/test_lack.py`](../../../tests/module/lifecycle/doctor/mcp/test_lack.py) | Added | [1-87](../../../tests/module/lifecycle/doctor/mcp/test_lack.py#L1) | +87 | −0 |
| [`tests/module/mcp/answer/item.py`](../../../tests/module/mcp/answer/item.py) | Added | [1-17](../../../tests/module/mcp/answer/item.py#L1) | +17 | −0 |
| [`tests/module/mcp/answer/listing.py`](../../../tests/module/mcp/answer/listing.py) | Added | [1-20](../../../tests/module/mcp/answer/listing.py#L1) | +20 | −0 |
| [`tests/module/mcp/answer/test_answer.py`](../../../tests/module/mcp/answer/test_answer.py) | Added | [1-127](../../../tests/module/mcp/answer/test_answer.py#L1) | +127 | −0 |
| [`tests/module/mcp/catalog/test_catalog.py`](../../../tests/module/mcp/catalog/test_catalog.py) | Added | [1-85](../../../tests/module/mcp/catalog/test_catalog.py#L1) | +85 | −0 |
| [`tests/module/mcp/dispatch/stand_in_tool.py`](../../../tests/module/mcp/dispatch/stand_in_tool.py) | Added | [1-43](../../../tests/module/mcp/dispatch/stand_in_tool.py#L1) | +43 | −0 |
| [`tests/module/mcp/dispatch/test_dispatch.py`](../../../tests/module/mcp/dispatch/test_dispatch.py) | Added | [1-117](../../../tests/module/mcp/dispatch/test_dispatch.py#L1) | +117 | −0 |
| [`tests/module/mcp/library/test_library.py`](../../../tests/module/mcp/library/test_library.py) | Added | [1-63](../../../tests/module/mcp/library/test_library.py#L1) | +63 | −0 |
| [`tests/module/mcp/server/factory/test_factory.py`](../../../tests/module/mcp/server/factory/test_factory.py) | Added | [1-76](../../../tests/module/mcp/server/factory/test_factory.py#L1) | +76 | −0 |
| [`tests/module/mcp/server/test_server.py`](../../../tests/module/mcp/server/test_server.py) | Added | [1-91](../../../tests/module/mcp/server/test_server.py#L1) | +91 | −0 |
| [`tests/module/mcp/tool/board/test_board.py`](../../../tests/module/mcp/tool/board/test_board.py) | Added | [1-70](../../../tests/module/mcp/tool/board/test_board.py#L1) | +70 | −0 |
| [`tests/module/mcp/tool/conftest.py`](../../../tests/module/mcp/tool/conftest.py) | Added | [1-98](../../../tests/module/mcp/tool/conftest.py#L1) | +98 | −0 |
| [`tests/module/mcp/tool/doctor/test_doctor.py`](../../../tests/module/mcp/tool/doctor/test_doctor.py) | Added | [1-70](../../../tests/module/mcp/tool/doctor/test_doctor.py#L1) | +70 | −0 |
| [`tests/module/mcp/tool/progress/test_progress.py`](../../../tests/module/mcp/tool/progress/test_progress.py) | Added | [1-51](../../../tests/module/mcp/tool/progress/test_progress.py#L1) | +51 | −0 |
| [`tests/module/mcp/tool/ticket/test_ticket.py`](../../../tests/module/mcp/tool/ticket/test_ticket.py) | Added | [1-46](../../../tests/module/mcp/tool/ticket/test_ticket.py#L1) | +46 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +265 | −8 |
| **103 files** | | | **+6351** | **−11** |
<!-- /changes -->

- [`src/hscaffold/command/mcp/mcp.py`](../../../src/hscaffold/command/mcp/mcp.py), lines [`src/hscaffold/command/mcp/mcp.py:19-89`](../../../src/hscaffold/command/mcp/mcp.py#L19-L89), and [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py), line [`src/hscaffold/command/hscaffold.py:19`](../../../src/hscaffold/command/hscaffold.py#L19) and [`src/hscaffold/command/hscaffold.py:139`](../../../src/hscaffold/command/hscaffold.py#L139): the `mcp serve` command and its registration.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`src/hscaffold/conf/app.yaml:8367-8430`](../../../src/hscaffold/conf/app.yaml#L8367-L8430), and [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), from [`src/hscaffold/conf/README.md:429`](../../../src/hscaffold/conf/README.md#L429): the catalogue of the four tools and its description.
- [`src/hscaffold/model/module/mcp/catalog/entry/entry.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/entry.py), [`src/hscaffold/model/module/mcp/catalog/catalog.py`](../../../src/hscaffold/model/module/mcp/catalog/catalog.py), [`src/hscaffold/model/module/mcp/catalog/entry/enums.py`](../../../src/hscaffold/model/module/mcp/catalog/entry/enums.py): the models of the catalogue.
- [`src/hscaffold/model/module/mcp/answer/answer.py`](../../../src/hscaffold/model/module/mcp/answer/answer.py), [`src/hscaffold/model/module/mcp/answer/text/text.py`](../../../src/hscaffold/model/module/mcp/answer/text/text.py), [`src/hscaffold/model/module/mcp/argument/argument.py`](../../../src/hscaffold/model/module/mcp/argument/argument.py), [`src/hscaffold/model/module/mcp/description/description.py`](../../../src/hscaffold/model/module/mcp/description/description.py), [`src/hscaffold/model/module/mcp/progress/progress.py`](../../../src/hscaffold/model/module/mcp/progress/progress.py): the answer, the untrusted text, the arguments, the listed tool and the ticket progress, each with its grouped exceptions in the folders of the table.
- [`src/hscaffold/module/mcp/library/library.py`](../../../src/hscaffold/module/mcp/library/library.py), [`src/hscaffold/module/mcp/catalog/catalog.py`](../../../src/hscaffold/module/mcp/catalog/catalog.py), [`src/hscaffold/module/mcp/exception/mcp_errors.py`](../../../src/hscaffold/module/mcp/exception/mcp_errors.py): the library probe, the catalogue reader and the errors of the module, re-exported by [`src/hscaffold/module/mcp/exception/__init__.py`](../../../src/hscaffold/module/mcp/exception/__init__.py).
- [`src/hscaffold/module/mcp/answer/answer.py`](../../../src/hscaffold/module/mcp/answer/answer.py), lines [`src/hscaffold/module/mcp/answer/answer.py:103-122`](../../../src/hscaffold/module/mcp/answer/answer.py#L103-L122) and [`src/hscaffold/module/mcp/answer/answer.py:187-228`](../../../src/hscaffold/module/mcp/answer/answer.py#L187-L228): moving the untrusted text, masking, building and restoring an answer.
- [`src/hscaffold/module/mcp/dispatch/dispatch.py`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py), lines [`src/hscaffold/module/mcp/dispatch/dispatch.py:85-142`](../../../src/hscaffold/module/mcp/dispatch/dispatch.py#L85-L142): listing and calling the tools.
- [`src/hscaffold/module/mcp/tool/tool.py`](../../../src/hscaffold/module/mcp/tool/tool.py), [`src/hscaffold/module/mcp/tool/board/board.py`](../../../src/hscaffold/module/mcp/tool/board/board.py), [`src/hscaffold/module/mcp/tool/ticket/ticket.py`](../../../src/hscaffold/module/mcp/tool/ticket/ticket.py), [`src/hscaffold/module/mcp/tool/progress/progress.py`](../../../src/hscaffold/module/mcp/tool/progress/progress.py), [`src/hscaffold/module/mcp/tool/doctor/doctor.py`](../../../src/hscaffold/module/mcp/tool/doctor/doctor.py): the base tool and the four tools.
- [`src/hscaffold/module/mcp/server/server.py`](../../../src/hscaffold/module/mcp/server/server.py) and [`src/hscaffold/module/mcp/server/factory/factory.py`](../../../src/hscaffold/module/mcp/server/factory/factory.py): the `AsyncRunnable` server and its factory.
- [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), lines [`src/hscaffold/module/lifecycle/doctor/doctor.py:382-404`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L382-L404) and [`src/hscaffold/module/lifecycle/doctor/doctor.py:582-583`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L582-L583): the line about a missing library.
- [`pyproject.toml`](../../../pyproject.toml), lines [`pyproject.toml:20-22`](../../../pyproject.toml#L20-L22) and [`pyproject.toml:72`](../../../pyproject.toml#L72), and [`uv.lock`](../../../uv.lock): the extra `mcp` (`mcp>=1.10,<2`), also in the development group so that CI tests it.
- [`README.md`](../../../README.md), [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) (lines [`docs/manual/f03-harness-lifecycle.md:162-210`](../../../docs/manual/f03-harness-lifecycle.md#L162-L210)), [`src/hscaffold/module/mcp/README.md`](../../../src/hscaffold/module/mcp/README.md), [`src/hscaffold/model/module/mcp/README.md`](../../../src/hscaffold/model/module/mcp/README.md), [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) and [`tests/contract/README.md`](../../../tests/contract/README.md): the documentation of the command, the server, its models, the doctor line and the contract suite.
- [`tests/contract/mcp/catalog/contract.py`](../../../tests/contract/mcp/catalog/contract.py), [`tests/contract/mcp/catalog/test_catalog.py`](../../../tests/contract/mcp/catalog/test_catalog.py): the catalogue contract, which names any writing tool that is added.
- [`tests/contract/mcp/server/test_stdio.py`](../../../tests/contract/mcp/server/test_stdio.py), [`tests/contract/mcp/server/test_read_only.py`](../../../tests/contract/mcp/server/test_read_only.py), [`tests/contract/mcp/server/test_untrusted.py`](../../../tests/contract/mcp/server/test_untrusted.py), [`tests/contract/mcp/server/fake/host.py`](../../../tests/contract/mcp/server/fake/host.py) and the other files of that folder: the server driven over standard input and output against stand-ins.
- The remaining tests in the table mirror the source folder by folder, such as [`tests/module/mcp/server/factory/test_factory.py`](../../../tests/module/mcp/server/factory/test_factory.py), [`tests/module/mcp/dispatch/test_dispatch.py`](../../../tests/module/mcp/dispatch/test_dispatch.py), [`tests/module/lifecycle/doctor/mcp/test_lack.py`](../../../tests/module/lifecycle/doctor/mcp/test_lack.py) and [`tests/command/mcp/test_mcp.py`](../../../tests/command/mcp/test_mcp.py).

## 🧪 How to test it

```bash
uv sync --extra mcp
uv run pytest tests/model/module/mcp -n 2
uv run pytest tests/module/mcp -n 2
uv run pytest tests/contract/mcp -n 2
uv run pytest tests/command/mcp tests/module/lifecycle/doctor/mcp -n 2
uv run hscaffold mcp serve --help
```

The first tests cover the models and the module, the contract tests drive the real server as a child process, and the last tests cover the command and the doctor line.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): 46147 passed, 59 skipped, 73 xfailed.
- [Harness pytest](tests-evidences/pytest-harness.txt): 4420 passed.
- [Ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [Ruff format](tests-evidences/ruff-format.txt): the format check of the ticket's files.
- [Mypy](tests-evidences/mypy.txt): no issues found.
- [Onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds `origin/develop`.
- [Plan check](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt) and [folder limit](tests-evidences/structure-with-open-tickets.txt): no failure.
- [Verdict](tests-evidences/verdict.json): passed. The [review findings](tests-evidences/review-findings.json) hold no blocking finding.

Criterion 10 (Windows, macOS and Linux) is proven here on Linux only. The CI matrix covers the others.

## 🧐 Assumptions accepted

- The fix for finding 2 documents the masking gap and does not change the code. Accepted for this round: the previous finding offered this as one fix, and changing the factory needs a plan change (TKT-11). No current answer field carries a token, which [`tests/contract/mcp/server/test_untrusted.py`](../../../tests/contract/mcp/server/test_untrusted.py) shows, so criterion 5 holds. The code fix is recorded as a follow-up.
- The fix diff also holds hunks in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) (board-gantt, untrusted-briefs), [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) and [`tests/contract/README.md`](../../../tests/contract/README.md) (brief suite, review comments). They come from `origin/develop` moving since tree 6e4327f2, not from this ticket: both sections are on `origin/develop`. [`tests/contract/mcp/server/fake/host.py`](../../../tests/contract/mcp/server/fake/host.py) now takes `lease`, which matches `FakeGitHost.push_branch` on `origin/develop`.

## 🔜 Follow-ups

The follow-ups of the first review round are kept in [PROGRESS.md](PROGRESS.md).

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/mcp/server/factory/factory.py`](../../../src/hscaffold/module/mcp/server/factory/factory.py) [`src/hscaffold/module/mcp/answer/answer.py`](../../../src/hscaffold/module/mcp/answer/answer.py) [`tests/module/mcp/server/factory/test_factory.py`](../../../tests/module/mcp/server/factory/test_factory.py) [`tests/contract/mcp/server/test_untrusted.py`](../../../tests/contract/mcp/server/test_untrusted.py) [`src/hscaffold/module/mcp/README.md`](../../../src/hscaffold/module/mcp/README.md) [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | The READMEs and the manual are now honest that a served answer masks only the builder's own empty `SecretMask`. Close the gap in code: have `McpServerFactory.create` hand `McpAnswerBuilder` the `SecretMask` on the `hscaffold` log handlers, the way `CredentialStore._masks` finds it ([`src/hscaffold/core/credential/store.py:96-108`](../../../src/hscaffold/core/credential/store.py#L96-L108)). Add a test that a secret registered through the logging kit is masked in a served answer. Then remove the "not yet masked" wording from [`src/hscaffold/module/mcp/README.md:59-62`](../../../src/hscaffold/module/mcp/README.md#L59-L62) and [`docs/manual/f03-harness-lifecycle.md:168-169`](../../../docs/manual/f03-harness-lifecycle.md#L168-L169). |
| [`src/hscaffold/module/mcp/README.md`](../../../src/hscaffold/module/mcp/README.md) [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | The new caveat says "the tools read only the board, the ticket and the progress files" ([`src/hscaffold/module/mcp/README.md:61`](../../../src/hscaffold/module/mcp/README.md#L61), [`docs/manual/f03-harness-lifecycle.md:169`](../../../docs/manual/f03-harness-lifecycle.md#L169)). The `doctor` tool also reads the installation's diagnosis, so add it, or say "the project state the four tools read". Step 4 ([`src/hscaffold/module/mcp/README.md:97`](../../../src/hscaffold/module/mcp/README.md#L97)) also dropped the true fact that the tool's output model is sent in `_meta` (`output-model`), and now calls `outputSchema` "metadata". Say "with the output schema of McpAnswer, the same for every tool, and its output model in its metadata". |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Line [`docs/manual/f03-harness-lifecycle.md:168`](../../../docs/manual/f03-harness-lifecycle.md#L168) is longer than 120 characters after the fix. Rewrap the paragraph like its neighbours. |
