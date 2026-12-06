# 纸片木偶 v3 · parts_v2 拼装 + 绑骨摆动

<p align="center">
  <img src="screenshots/01-assembled.png" width="32%" alt="分件拼装结果">
  <img src="screenshots/02-parts.png" width="32%" alt="12 个独立部件">
  <img src="screenshots/03-strip.png" width="32%" alt="摆动循环的 8 个关键帧">
</p>

把 14 张分件贴图按人体结构重新拼装，绑骨后输出摆动循环。不是分层叠图，而是独立部件 + 骨骼驱动。

## 目录

| 路径 | 内容 |
|---|---|
| `v2/` `v3/` | 两版装配工程与合成脚本 |
| `v2/comp/` | 12 张 1080×1920 同画布部件 |
| `layers/` `assets/` | 分件素材 |
| `parts_v2.py` | 分件解析 |
| `build2.jsx` `build3.jsx` | 装配、绑定、关键帧 |
| `audit.py` `analyze.py` `bg.py` `cell_quality.py` | 自检与质量分析 |
| `README_v2_walk.md` | v2 走路版说明 |
| `examples/work-preview/` | 19 张工作过程预览 |

## 产出

- `puppet_sway3.mp4`：1080×1920 / 30fps / 4s，H.264
- `puppet_sway3_alpha.mov`：ProRes 4444 带透明通道，190MB
- `puppet3.ecproj`：EffectCraft 工程

**上述大文件（mp4 / mov / ecproj / blend / raw）不随仓库分发。**

## 关键判断

- 脸是“小头”、五官是“大头”，五官统一缩到 0.40 倍才自洽。
- 前发底部有透明脸洞，1:1 盖住脸部。
- 绑骨后第 0 帧与拼装图逐像素比对，平均差 0.02/255。
- 循环接缝 119→0 帧差与相邻帧差同量级。

## 📥 成片下载

成片已发布到 [Release v1.0.0](https://github.com/che1008611/paper-puppet-dance/releases/tag/v1.0.0)。
## 许可证

代码与文档采用 MIT License，见 `LICENSE`。分件贴图与角色设计按原素材授权。