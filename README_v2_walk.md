# 纸片木偶走路动画 v2（10 个自由部件 / EffectCraft 0.23.1 headless）

## 交付物

| 文件 | 说明 |
|---|---|
| `out/puppet_walk2.mp4` | 成片 1080×1920 / 30fps / 6.4s / 192 帧 / H.264 15Mbps，8 个循环，首尾逐像素无缝 |
| `out/puppet_walk_alpha2.mov` | 同款 ProRes 4444（`yuva444p12le`）带透明通道，48.9% 全透明 / 2.9% 半透明边缘 |
| `out/puppet2.ecproj` | EffectCraft 工程（含背景），可直接 GUI 打开继续调 |
| `out/puppet2_nobg.ecproj` | 同上，背景层已关闭（渲 alpha 用） |
| `out/parts2.png` | 10 个部件一览（棋盘格底） |
| `out/strip2.png` | 一个循环 8 个相位的缩略条 |
| `assets5/` | **10 个自由部件**，1536×2752 同画布 RGBA |
| `build2.jsx` | 装配 + 绑定 + 关键帧脚本 |
| `parts_v5.py` | 部件切分脚本（可重跑） |
| `work/pack_only.jpg` | 图包「只用压缩包素材」拼装测试结果 |

## 一、先做的测试：压缩包能不能自己拼出这张图？

**结论：不能。** 压缩包里的 8 张图是**零件表**，不是同一画布的分层：

| 图包里的文件 | 实际内容 | 能否直接叠 |
|---|---|---|
| back_hair | 头发后片（768×1376，是原图的一半分辨率） | 能，SIFT 配准误差≈0 |
| bangs | 刘海 + 发饰 | 能 |
| side_hair | 侧发丝（洋红=身体剪影，白=背景） | 能，但需要专门抠法 |
| torso | **只有上半身衬衫+泡泡袖**（y 335–983） | 能 |
| 分镜表其余 9 格 | 面部五官、下装、外搭、前臂、手脚、鞋… | **各自独立排版，和立绘对不上** |

- 只用图包 7 层叠加：**覆盖率 75.0%**，缺整个裙装、脸、披肩、手套、鞋（见 `work/pack_only.jpg`，粉色格子就是缺的部分，眼睛还浮在头发上）。
- 图包里的 12 格拼图板（`work/cells/`）虽然是完整 13 个部件，但只有 1/6 分辨率，SIFT 只配准上「下装」一格，其余全部退化。
- 因此：**头发三层用图包的剪影**（它们本来就和立绘对齐），**其余部件从立绘上按互斥区域切**——每个像素只属于一个部件，所以不可能再出现重影（v1 的问题就是整图叠在分层上）。

## 二、10 个自由部件（`assets5/`）

| 部件 | 来源 | 说明 |
|---|---|---|
| `back_hair.png` | 图包剪影 | 可见处取原画颜色；被身体挡住的部分取图包发色（晃出去时露出的是头发，不是裙布） |
| `side_hair.png` | 图包剪影 | 洋红键控 + 白底剔除，只留两缕前发 |
| `bangs.png` | 图包剪影 | 刘海 + 发饰 |
| `torso.png` | 图包剪影 | 衬衫 / 泡泡袖 / 领结 |
| `skirt.png` | 立绘 | 裙 + 腰封 + 披肩，已剔除前发丝（留给 side_hair，防止运动时出现双影） |
| `face.png` | 立绘 | 脸 + 五官，剔除刘海/侧发/衣领 |
| `armL.png` / `armR.png` | 立绘 | 小臂 + 手套，剔掉横穿手臂的发丝 |
| `bootL.png` / `bootR.png` | 立绘 | 左右靴分开切（x=784 分界） |

全部 1536×2752 同画布、同坐标系，**任何一张都可以单独移动/旋转/换色而不影响其它部件**。
重影防治靠三点：① 部件互斥（每个像素只归属一个部件）；② 前发丝从裙装里挖掉；③ 玛金边缘反解混合（`(C-(1-a)·255)/a`）去掉紫边。

装配后逐像素对比原画：覆盖率 99.2%，平均色差 **2.78/255**，差值 >30 的像素只有 **1.8%**（全在发丝边缘的抗锯齿上）——等于原画的还原度。

## 三、骨架

```
Rig_Hip (Null @ 768,1150 胯)            ±2.6° 摆动 + 9px 颠簸
├─ BackHair   锚点(768,320) 后发        ∓2.0°
├─ BootL      锚点(682,2390) 左脚        ±16° + 抬 6px
├─ BootR      锚点(900,2390) 右脚        ∓16° + 抬 6px
├─ Skirt      锚点(768,1150) 裙          ±1.4°
└─ Torso      锚点(768,1150) 上身
   ├─ ArmL    锚点(465,940) 左小臂       ∓12°
   ├─ ArmR    锚点(1087,940) 右小臂      ±12°
   ├─ Face    锚点(768,470) 脖子         ∓2.8°
   ├─ SideHair锚点(768,400) 前发         ∓3.5°
   └─ Bangs   锚点(768,200) 刘海         ∓1.6°
```

- 24 帧一个周期（0.8s 两步），关键帧在 0/6/12/18/24，全部 `loopOut("cycle")`；第 24 帧与第 0 帧渲染结果**逐像素完全相同**。
- 合成 1080×1920，立绘缩放 65%，偏移 (41, 65.5)：`comp = master×0.65 + (41,65.5)`。
- 关键帧打在**父级空间**：BootL/BootR 的位置先读 `.value` 再偏移，否则会被当成合成坐标顶出画面（踩过的坑）。

## 四、想改

- 幅度：`build2.jsx` 里 `key(...)` 的数值。
- 快慢：`DUR`（总时长）与关键帧间距，保持 `DUR*30/CYCLE` 为整数。
- 换角色：把 `assets5/` 换掉，锚点按新关节改。
- 重切部件：`parts_v5.py`（依赖 `work/master.jpg` 与 `layers/`）。

## 五、命令速查

```bash
E="D:/软件66/EffectCraft/effectcraft-cli.exe"
uv run --python 3.12 --with numpy --with pillow --with opencv-python-headless python parts_v5.py
"$E" --empty --save-as out/puppet2.ecproj script build2.jsx
"$E" --project out/puppet2.ecproj --save-as out/puppet2_nobg.ecproj script nobg2.jsx
"$E" --project out/puppet2.ecproj render --comp PuppetWalk --out out/puppet_walk2.mp4 --format h264 --fps 30 --bitrate 15000
"$E" --project out/puppet2_nobg.ecproj render --comp PuppetWalk --out out/puppet_walk_alpha2.mov --format prores --prores 4444 --channels rgba --fps 30
```

全局参数写在子命令之前；`--frame N` 0 基；`setValueAtTime` 用秒；表达式写错静默失败（必须渲帧验像素）。

## 六、PhotoCraft（相当于 PS）怎么接

纯 headless CLI：`photocraft-cli.exe <convert|info|run|batch|droplet|commands|mcp|serve>`。

```bash
P="D:/软件66/PhotoCraft/photocraft-cli.exe"
"$P" run "in.jpg" --cmd layer.removeBackground --params '{}' \
  --cmd layer.quickExportAsPng --params '{"path":"D:/out/cutout.png"}'
```

`layer.removeBackground` 内部已带 Select Subject；`layer.quickExportAsPng` 自己落盘。
MCP 模式（26 个工具）里 `layer.quickExportAsPng` 会被 ambient path 拒掉，导出改用 `doc_export`。
其它常用 ID：`select.subject` / `select.colorRange` / `select.refineEdge` / `layer.matting.defringe` / `file.export.layersToFiles`。

## 七、坑（实测）

- 父级赋值后 position 改存**父空间**，画面不跳，但之后按合成坐标写 key 会把图层顶出画外。
- 图包是**一半分辨率**的（768×1376），头发边缘比原画软；所以只借它的剪影，颜色尽量取原画。
- `side_hair` 那张是多画布合成：洋红=身体剪影、白=背景，必须两条键都做，否则会带出洋红色块。
- MORPH_CLOSE 会在部件边缘补进背景像素 → 保存前统一 `alpha &= (原画非洋红)`，否则出现洋红色瘤。
- `ec.distort.ccbender` 参数能写但渲染零变化；`ec.transition.cctwister` 是转场。
- `File.exists` 恒为 false；路径只用正斜杠。
- 渲 192 帧 1080×1920：H.264 约 25s，ProRes 4444 约 29s。
