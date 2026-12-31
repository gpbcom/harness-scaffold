from __future__ import annotations

import asyncio
import json
from typing import ClassVar, Dict, List, Tuple

import psutil
import pytest
from pydantic import JsonValue, TypeAdapter

from tests.contract.mcp.server.client import McpStdioClient


class TestStdio:
    OUTPUT_MODELS: ClassVar[Dict[str, str]] = {
        "board-show": "BoardScreen",
        "ticket-status": "BoardTicketLine",
        "progress-report": "TicketProgress",
        "doctor": "Diagnostic",
        "pull-request-watch": "WatchTable",
    }
    OBJECT: ClassVar[TypeAdapter[Dict[str, JsonValue]]] = TypeAdapter(Dict[str, JsonValue])
    OBJECTS: ClassVar[TypeAdapter[List[Dict[str, JsonValue]]]] = TypeAdapter(List[Dict[str, JsonValue]])

    def _processes(self, pid: int) -> List[psutil.Process]:
        # On Windows the python of a virtual environment is a launcher whose child is the interpreter.
        process = psutil.Process(pid)
        return [process, *process.children(recursive=True)]

    def _sockets(self, process: psutil.Process) -> List[Tuple[str, str]]:
        try:
            return [(str(found.laddr), found.status) for found in process.net_connections(kind="inet")]
        except psutil.NoSuchProcess:
            return []
        except psutil.AccessDenied:
            try:
                every = psutil.net_connections(kind="inet")
            except psutil.AccessDenied:
                pytest.skip("Neither the process's connections nor the system's can be read.")
            return [
                (str(found.laddr), found.status)
                for found in every
                if found.pid == process.pid and found.status == psutil.CONN_LISTEN
            ]

    def test_the_tools_listed_are_the_five_of_the_catalogue(self, client: McpStdioClient) -> None:
        tools = asyncio.run(self._listed(client))

        assert sorted(str(tool["name"]) for tool in tools) == sorted(self.OUTPUT_MODELS)

    def test_each_tool_has_a_description_its_schemas_and_its_output_model(self, client: McpStdioClient) -> None:
        tools = asyncio.run(self._listed(client))

        assert tools
        for tool in tools:
            description = tool["description"]
            assert isinstance(description, str)
            assert description.strip()
            assert self.OBJECT.validate_python(tool["inputSchema"])["type"] == "object"
            output_schema = self.OBJECT.validate_python(tool["outputSchema"])
            assert set(self.OBJECT.validate_python(output_schema["properties"])) == {"tool", "result", "untrusted"}
            meta = self.OBJECT.validate_python(tool["_meta"])
            assert meta["output-model"] == self.OUTPUT_MODELS[str(tool["name"])]
            assert self.OBJECT.validate_python(tool["annotations"])["readOnlyHint"] is True

    def test_a_call_gives_the_structured_answer_and_the_same_answer_as_text(self, client: McpStdioClient) -> None:
        (result,) = asyncio.run(client.converse([("progress-report", {"ticket": "T1.01"})]))

        assert not result.get("isError")
        structured = self.OBJECT.validate_python(result["structuredContent"])
        assert structured["tool"] == "progress-report"
        (content,) = self.OBJECTS.validate_python(result["content"])
        assert content["type"] == "text"
        assert json.loads(str(content["text"])) == structured

    def test_a_refused_call_is_an_error_result_and_the_server_goes_on(self, client: McpStdioClient) -> None:
        refused, answered = asyncio.run(
            client.converse([("ticket-status", {"ticket": "T9.99"}), ("ticket-status", {"ticket": "T1.01"})])
        )

        assert refused["isError"] is True
        assert not answered.get("isError")

    def test_every_line_on_standard_output_is_a_json_rpc_message(
        self, client: McpStdioClient, tool_calls: List[Tuple[str, Dict[str, JsonValue]]]
    ) -> None:
        asyncio.run(client.converse(tool_calls))

        messages = client.messages()
        assert len(messages) >= len(tool_calls) + 1
        assert all(message["jsonrpc"] == "2.0" for message in self.OBJECTS.validate_python(messages))

    def test_the_logs_go_to_standard_error(self, client: McpStdioClient) -> None:
        asyncio.run(client.converse([("doctor", {})]))

        assert b"hscaffold" in client.stderr

    def test_the_server_opens_no_network_port(self, client: McpStdioClient) -> None:
        assert asyncio.run(self._sockets_while_serving(client)) == []

    def test_the_server_ends_with_code_0_once_its_input_closes(self, client: McpStdioClient) -> None:
        assert asyncio.run(self._exit_code(client)) == 0

    async def _listed(self, client: McpStdioClient) -> List[Dict[str, JsonValue]]:
        await client.start()
        await client.initialize()
        listed = await client.request("tools/list", {})
        await client.close()
        return self.OBJECTS.validate_python(listed["tools"])

    async def _sockets_while_serving(self, client: McpStdioClient) -> List[Tuple[str, str]]:
        await client.start()
        await client.initialize()
        await client.call_tool("doctor", {})
        assert client.process is not None
        assert client.process.returncode is None
        found = [socket for process in self._processes(client.process.pid) for socket in self._sockets(process)]
        await client.close()
        return found

    async def _exit_code(self, client: McpStdioClient) -> int:
        await client.start()
        await client.initialize()
        return await client.close()
