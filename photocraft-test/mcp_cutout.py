"""End-to-end cutout through the MCP server (JSON-RPC over stdio)."""
import json
import subprocess

EXE = r"D:\软件66\PhotoCraft\photocraft-cli.exe"
ROOT = r"D:\<projects>\projects\puppet-dance\photocraft-test"

proc = subprocess.Popen(
    [EXE, "mcp", "--automation-read-root", ROOT, "--automation-write-root", ROOT],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True, encoding="utf-8", bufsize=1,
)
_id = [0]


def rpc(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        _id[0] += 1
        msg["id"] = _id[0]
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    line = proc.stdout.readline()
    if not line:
        raise SystemExit("no response: " + method + " stderr=" + proc.stderr.read())
    return json.loads(line)


def call(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    res = r.get("result", r)
    if res.get("isError"):
        print("ERROR", name, json.dumps(res, ensure_ascii=False)[:600])
    # content is [{type:text, text:"..."}]
    for c in res.get("content", []):
        txt = c.get("text", "")
        print(name, "->", txt[:400])
    return res


rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                   "clientInfo": {"name": "mcp-cutout", "version": "0.1"}})
rpc("notifications/initialized", None, notify=True)

call("doc_open", {"path": "in/input.jpg"})
call("command_run", {"id": "select.subject", "params": {}})
call("command_run", {"id": "layer.removeBackground", "params": {"refine": True}})
call("command_run", {"id": "select.colorRange", "params": {
    "select": "sampledColors", "color": "#fa00fa", "fuzziness": 30, "sampleAllLayers": True}})
call("command_run", {"id": "select.modify.expand", "params": {"radius": 2}})
call("command_run", {"id": "edit.clear", "params": {}})
call("command_run", {"id": "select.deselect", "params": {}})
call("command_run", {"id": "layer.matting.defringe", "params": {"width": 2}})
call("doc_export", {"path": "out/cutout_mcp.png", "format": "png"})
call("doc_close", {})

proc.stdin.close()
try:
    proc.wait(timeout=10)
except Exception:
    proc.kill()
