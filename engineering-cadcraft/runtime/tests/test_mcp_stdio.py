from __future__ import annotations

import asyncio
import json
import sys

from cadcraft_service import settings
from cadcraft_service.mcp import StdioMCPClient


FAKE_SERVER = r"""
import json
import os
import sys

log_path = os.environ["FAKE_MCP_LOG"]

def log(message):
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"argv": sys.argv[1:], "message": message}) + "\n")

print("fake MCP listo", file=sys.stderr, flush=True)
for line in sys.stdin:
    message = json.loads(line)
    log(message)
    if "id" not in message:
        continue
    method = message["method"]
    if method == "initialize":
        result = {
            "protocolVersion": message["params"]["protocolVersion"],
            "capabilities": {},
            "serverInfo": {"name": "fake-cadcraft", "version": "0"},
        }
    elif method == "tools/call":
        result = {
            "content": [{
                "type": "text",
                "text": json.dumps({"tool": message["params"]["name"], "arguments": message["params"]["arguments"]}),
            }]
        }
    else:
        response = {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": "unknown"}}
        print(json.dumps(response), flush=True)
        continue
    print(json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": result}), flush=True)
"""


def test_stdio_client_handshake_call_and_cleanup(tmp_path, monkeypatch):
    executable = tmp_path / "fake-cadcraft-cli"
    executable.write_text(f"#!{sys.executable}\n" + FAKE_SERVER)
    executable.chmod(0o755)
    log = tmp_path / "messages.jsonl"
    monkeypatch.setenv("CADCRAFT_CLI", str(executable))
    monkeypatch.setenv("FAKE_MCP_LOG", str(log))
    settings.get_settings.cache_clear()

    async def exercise():
        root = tmp_path / "isolated"
        root.mkdir()
        async with StdioMCPClient.session(root) as client:
            first, second = await asyncio.gather(
                client.call("inspect_drawing", {"entities": False}),
                client.call("execute", {"command": "undo", "params": {}}),
            )
            assert json.loads(first[0]["text"])["tool"] == "inspect_drawing"
            assert json.loads(second[0]["text"])["tool"] == "execute"
            assert "fake MCP listo" in client.stderr_tail()
            assert client.root == root
        assert client.closed
        assert client.process is not None
        assert client.process.returncode == 0

    asyncio.run(exercise())
    records = [json.loads(line) for line in log.read_text().splitlines()]
    messages = [record["message"] for record in records]
    assert messages[0]["method"] == "initialize"
    assert messages[0]["params"]["protocolVersion"] == "2025-06-18"
    assert messages[1]["method"] == "notifications/initialized"
    assert [message.get("id") for message in messages[2:]] == [2, 3]
    argv = records[0]["argv"]
    assert argv[:2] == ["mcp", "--headless"]
    assert argv.count(str(tmp_path / "isolated")) == 2
    settings.get_settings.cache_clear()
