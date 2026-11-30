"""Minimal MCP JSON-RPC over stdio client for photocraft-cli mcp."""
import json
import subprocess
import sys

EXE = r"D:\软件66\PhotoCraft\photocraft-cli.exe"
ROOT = r"D:\<projects>\projects\puppet-dance\photocraft-test"

proc = subprocess.Popen(
    [EXE, "mcp",
     "--automation-read-root", ROOT,
     "--automation-write-root", ROOT],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    text=True, encoding="utf-8", bufsize=1,
)

next_id = [0]


def rpc(method, params=None, notify=False):
    msg = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        msg["params"] = params
    if not notify:
        next_id[0] += 1
        msg["id"] = next_id[0]
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    if notify:
        return None
    line = proc.stdout.readline()
    if not line:
        err = proc.stderr.read()
        raise SystemExit("no response for %s; stderr=%s" % (method, err))
    return json.loads(line)


init = rpc("initialize", {
    "protocolVersion": "2024-11-05",
    "capabilities": {},
    "clientInfo": {"name": "photocraft-probe", "version": "0.1"},
})
print("INIT:", json.dumps(init, ensure_ascii=False)[:600])
rpc("notifications/initialized", None, notify=True)

tools = rpc("tools/list", {})
names = [t["name"] for t in tools.get("result", {}).get("tools", [])]
print("TOOL COUNT:", len(names))
for n in names:
    print(" -", n)

dump = {"initialize": init, "tools/list": tools, "toolNames": names}
with open(ROOT + r"\mcp-tools.json", "w", encoding="utf-8") as f:
    json.dump(dump, f, ensure_ascii=False, indent=2)

proc.stdin.close()
try:
    proc.wait(timeout=10)
except Exception:
    proc.kill()
