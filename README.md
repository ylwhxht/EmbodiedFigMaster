# Method Figure

**把论文中的关键变化画给读者看。** 输入论文、方法草稿或已有框图，得到可继续编辑的 SVG、清晰的 PNG 和说明示例边界的图注。

[English](README.en.md) · [安装与更新](docs/INSTALL.md) · [示例画廊](docs/GALLERY.md) · [评测记录](evaluation/README.md) · [更新日志](CHANGELOG.md) · [MIT](LICENSE)

![NeRF 机车示例。固定锅炉位置，观察两个机位的反光，再沿射线追踪粗细两次采样。](method-figure/references/plates/nerf.png)

*同一点为什么会有两种颜色？* 左侧的两个放大窗对准同一位置。读者可以沿黄铜箍找到高光，接着看观察方向进入网络的位置。右侧把沿射线的采样、颜色和权重放到一起。[从空目录重建这幅图](demo/nerf/README.md)

## 快速开始

在完整仓库根目录使用 Python 3.10 或更高版本。第一行预览，第二行安装到当前用户的 Codex 技能目录。安装器只用标准库。

```sh
python tools/install.py --dest "~/.agents/skills"
python tools/install.py --dest "~/.agents/skills" --apply
```

也可以将技能单包中的 `method-figure/` 放到所用客户端的技能目录。已有安装、Claude Code、项目级安装与恢复方法见[安装指南](docs/INSTALL.md)。无需迁移整套论文、下载图库或配置专用模型密钥。

在新会话中附上论文或方法正文，再提出具体的绘图任务。

> 使用 $method-figure 阅读这篇论文，画一张英文通栏总图。用同一个案例标出创新加在原架构的哪里，展示它如何改变下一步。请在 178 mm 宽度检查，并交付可编辑 SVG 和 PNG。

> 使用 $method-figure 保留这张图的视角、主干和配色。只修正放大框里的两条交叉引线，检查箭头是否仍落在正确的节点上。

## 选一个合适的起点

| 你需要什么 | 技能会关注什么 | 示例 |
|---|---|---|
| 方法总览 | 原架构、创新位置、输入输出与反馈去向 | [Swin Transformer](method-figure/references/plates/swin.png) |
| 机制分图 | 同一对象改变前后的可见差异 | [Transformer 因果遮罩，直接打开 SVG](demo/decoder-mask/decoder-mask.svg) |
| 多状态对照 | 哪些值先读、哪些值后写，时间与身份是否一致 | [MoCo](method-figure/references/plates/moco.png) |
| 公式图解 | 从同一组条件概率追到两种算分结果 | [RAG · 熊猫](method-figure/references/plates/rag.png) · [RAG · 行星](method-figure/references/plates/rag2.png) |

图形结构由方法决定。默认使用白底、手写短注、数学字体、局部放大与独立插图。可以指定期刊画风、栏宽或要保留的布局。需要实物或场景时，按本次内容制作，记录提示词、渲染源或坐标变换。

## 试用本地编辑器

有 Node.js 的环境可以在仓库根目录运行下面的命令。编辑器生成后可直接用浏览器离线打开，不依赖在线服务。

```sh
node method-figure/scripts/editor.cjs build/edit.html demo/decoder-mask/decoder-mask.svg
```

点击文字修改标签和上下标，选择路径、分组或图片进行移动或替换。关闭前请另存 SVG。公式由分段文本、符号和线条组成，照片与三维渲染可以独立替换。更改共享底图时，既有裁切会保留，取色和定位标记需复查。

## 范围与验证

- 目标是研究方法插图。论文实验结果需要可追溯的真实数据。仓库中的场景、训练样本和示例概率只用于解释机制。
- 技能本体独立存放在 [method-figure](method-figure/SKILL.md)。[脚本与依赖](docs/INSTALL.md)按需使用。字体文件和图像生成服务不随包提供。
- 开发者先用 `python -m pip install -r requirements-dev.txt` 安装验证依赖，再运行 `python tools/validate.py` 检查技能、插件元数据和链接。参见[贡献与发布](CONTRIBUTING.md)了解测试、可重复打包和 SHA-256 校验。
- 仓库组织参考了 [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)。Method Figure 可独立安装，无需其余技能。示例论文与素材说明见[画廊](docs/GALLERY.md)。

Copyright © 2026 Method Figure contributors · [MIT License](LICENSE)
