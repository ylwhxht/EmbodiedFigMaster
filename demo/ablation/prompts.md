# 五组绘图 Prompt

每个会话只收到下列一条任务消息。相应的 method.txt 和 repo/ 已预先放进工作目录。两边分别使用 [CCF-A Skills 0.1.0](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab) 和 [FigMaster-Skill 3.2.0](https://github.com/ylwhxht/FigMaster-Skill/tree/37c36e763cb2ee7e71109577a5692c8d8ab66b0c) 的完整仓库快照。没有附加用户截图。FigMaster 使用其手写版，仓库中包含部分同题示例。

两组初稿均未指定标注语言。发布时将其中八张图的中文标注译为英文，并调整了文字间距。下方保留实际发给 Agent 的原始 Prompt。

复现英文版时，在两组 Prompt 中都加上这句。

> Use English for all text in the figure, including headings, labels, legends, examples, and annotations.

## NeRF

[方法文字](nerf/method.txt) · [CCF-A Skills 英文图](nerf/ccf-a.png) [SVG](nerf/ccf-a.svg) · [FigMaster-Skill 英文图](nerf/figmaster.png) [SVG](nerf/figmaster.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a1。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b1。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

## Swin Transformer

[方法文字](swin/method.txt) · [CCF-A Skills 英文图](swin/ccf-a.png) [SVG](swin/ccf-a.svg) · [FigMaster-Skill 英文图](swin/figmaster.png) [SVG](swin/figmaster.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a2。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b2。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

## MoCo

[方法文字](moco/method.txt) · [CCF-A Skills 英文图](moco/ccf-a.png) [绘图源码](moco/ccf-a.cjs) · [FigMaster-Skill 英文图](moco/figmaster.png) [SVG](moco/figmaster.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a3。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b3。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

## RAG

[方法文字](rag/method.txt) · [CCF-A Skills 英文图](rag/ccf-a.png) [SVG](rag/ccf-a.svg) · [FigMaster-Skill 英文图](rag/figmaster.png) [SVG](rag/figmaster.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a4。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b4。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

## MAE

[方法文字](mae/method.txt) · [CCF-A Skills 英文图](mae/ccf-a.png) [SVG](mae/ccf-a.svg) · [FigMaster-Skill 英文图](mae/figmaster.png) [SVG](mae/figmaster.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a5。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b5。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```
