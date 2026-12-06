"""The agent's only tool, as a small MCP server (standard input and output). No shell, so nothing the agent writes can be changed or run by one.
Copied into each agent's folder; it passes commands to the harness through ./.mailbox and can do nothing else."""
import json
import sys
import time
import uuid
from pathlib import Path

BOX = Path(__file__).resolve().parent / ".mailbox"
TOOL = {"name": "run", "description": "Do things at the desk: read, look up, order, write to the owner, manage jobs. Give several commands at once whenever one doesn't depend on another's answer.",
        "inputSchema": {"type": "object", "required": ["commands"], "properties": {"commands": {
            "type": "array", "items": {"type": "array", "items": {"type": "string"}},
            "description": 'Each command is a list of words; a longer text is one item. Example: [["read","N0012"],["facts"],["job","wait","J2","--wake","2026-03-01","--note","Told the owner."]]'}}}}


def ask(argv: list) -> str:
    rid = uuid.uuid4().hex
    tmp, out = BOX / f".req-{rid}.tmp", BOX / f"resp-{rid}.json"
    tmp.write_text(json.dumps({"id": rid, "argv": [str(x) for x in argv]}))
    tmp.replace(BOX / f"req-{rid}.json")
    for _ in range(8000):
        if out.exists():
            text = json.loads(out.read_text())["out"]
            out.unlink()
            return text
        time.sleep(0.05)
    return "error: the desk did not answer in time"


def main() -> None:
    for line in sys.stdin:
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if "id" not in m:
            continue
        r: dict = {"jsonrpc": "2.0", "id": m["id"]}
        if m["method"] == "initialize":
            r["result"] = {"protocolVersion": m["params"].get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}}, "serverInfo": {"name": "desk", "version": "1"}}
        elif m["method"] == "tools/list":
            r["result"] = {"tools": [TOOL]}
        elif m["method"] == "tools/call":
            cs = m["params"].get("arguments", {}).get("commands") or []
            cs = [cs] if cs and all(isinstance(x, str) for x in cs) else cs
            text = "\n\n".join(f"> {' '.join(map(str, c))[:120]}\n{ask(c)}" for c in cs if c) or "give a list of commands"
            r["result"] = {"content": [{"type": "text", "text": text}]}
        elif m["method"] == "ping":
            r["result"] = {}
        else:
            r["error"] = {"code": -32601, "message": "not supported"}
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
