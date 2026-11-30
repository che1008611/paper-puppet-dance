# EffectCraft 0.23.1 headless 冒烟结论

**可行**。脚本建模、关键帧、表达式、父级、单帧/视频渲染全部跑通。全局选项（`--empty`/`--project`/`--save-as`）必须写在子命令之前。

```bash
E="D:/软件66/EffectCraft/effectcraft-cli.exe"
"$E" --empty --save-as out/puppet.ecproj script pipeline.jsx
"$E" --project out/puppet.ecproj render-frame --comp Puppet_Dance --time 0.2 --out out/frame_0.2.png --transparent
"$E" --project out/puppet.ecproj render --comp Puppet_Dance --out out/puppet_walk.mp4 --format h264 --fps 30 --start 0 --end 1
"$E" --project out/puppet.ecproj props Puppet_Dance Torso
"$E" --project out/puppet.ecproj get Puppet_Dance Torso 'Effects/Twirl/Angle' --time 1.2
```

## 关键结论
1. 合成 1080x1920 / 30fps / 3s 读写正确；mp4 = h264 1080x1920、30 帧、1.000s（ffprobe 实测）。
2. 单位：`position`/`anchorPoint` 均为**图层像素**（400px 图默认 anchor 200,200；200,400 即底边）；Twirl 的 `center` 是 0–1 归一化、`radius` 是 0–100 标量；时间一律秒，`setValueAtTime` 用合成时间，CLI `prop.addKey --time` 默认图层时间。
3. 父级：赋值后 position 改存父空间（540,1100 → 50,-330）但画面不跳；绕 Null 转 25°，质心到轴距恒 520.3px，证明轴心=Null 位置。
4. 形变：能做出「身体扭转」的只有 Warp（`warpStyle=14` Twist、`warpAxis=1` Vertical、`bend`）与 Twirl（`angle`）；`ec.distort.ccbender`（Flexible Bend）参数写得进但渲染**零像素变化**；`ec.transition.cctwister` 是转场，需 Backside 层。
5. 表达式：`loopOut("cycle")` 写入并正确求值（0.2s→5°、1.2s→15°）；但表达式写错（未定义函数、语法错）**不报错**、静默回落关键帧值，渲染也无警告，只能靠像素验收。
6. 像素验证 0.2s vs 1.2s：meanAbsDiff 0.2875、max 255、变化 5283px（整帧 0.25%、躯干框内 5.5%）。并排图见 `out/compare_0.2_vs_1.2.png`。

## 踩坑清单
- `writeLn` 直出 stdout；错误格式 `pipeline.jsx:4:1: ReferenceError: ...`，exit 1，之前输出仍打印。
- AE 名 `layer.effects.addProperty("Twirl")` 可用，也接受 `"ec.distort.twirl"`；CLI 侧叫 `effect.apply`（无 `effects.addProperty`），无 `comp.layers.addItem`。
- `File.exists` 恒为 false（未实现），别拿它校验素材；路径只用正斜杠。
- CLI 每次调用重读文件且不落盘：`prop.set`/`prop.addKey` 必须同一条命令加 `--save`。
- 不加 `--empty` 会载入 demo 工程。
- `loopOut` 周期=首末关键帧差：0s/0.5s 两键在 0.2s 与 1.2s 同相位，会得到 0 差异的假阴性，故改用 0/1/2s 三键。
- 越界关键帧只给 warning（outside the layer's active range），不中断。
