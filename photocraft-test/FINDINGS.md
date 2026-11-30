# PhotoCraft 脚本化验证（Windows / Git Bash）

结论：可全脚本化，`photocraft-cli.exe` 是无 GUI 的 headless 引擎，跑完不留窗口。

## 一行命令抠图 + 导 alpha PNG
```bash
photocraft-cli.exe run "in/input.jpg" \
  --cmd layer.removeBackground --params '{}' \
  --cmd layer.quickExportAsPng --params '{"path":"D:/.../out/cutout.png"}'
```
`layer.removeBackground` 自带 Select Subject，把 Background 转普通层并加蒙版；`layer.quickExportAsPng` 按图层边界裁切导出 RGBA。发丝间残留洋红可再加：
`select.colorRange {"select":"sampledColors","color":"#fa00fa","fuzziness":30}` → `select.modify.expand {"radius":2}` → `edit.clear` → `select.deselect` → `layer.matting.defringe {"width":2}`。

## mcp.json
```json
{"mcpServers":{"photocraft":{"command":"D:/软件66/PhotoCraft/photocraft-cli.exe",
"args":["mcp","--automation-read-root","D:/.../photocraft-test",
"--automation-write-root","D:/.../photocraft-test"]}}}
```

## 坑
1. 路径用正斜杠；`--automation-*-root` 必须绝对路径，否则 MCP 读写全被拒。
2. 不需要 `--save`：quickExportAsPng 自己落盘，`--out` 只用于存 .pcraft。
3. MCP 下 `layer.quickExportAsPng` 被拒（ambient path），改 `doc_export`，且导出整幅画布不裁切。
4. 参数名是 `layer/path/refine`，不是 `file/save`；`file.export.layersToFiles` 要 `dir`。
5. 中文路径在 Git Bash 要双引号；打印中文先设 `PYTHONIOENCODING=utf-8`。
6. `select.subject` 后 `removeBackground` 会再算一次，可省。
