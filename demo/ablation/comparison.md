# 五组方法图的输入与改稿记录

[回首页](../../README.md) · [查看本轮两列图](index.html) · [历史手写版及原始提示](prompts.md)

每组左右使用同一个 method.txt。下面列出实际发给 Agent 的任务消息。输入没有附带用户的参考图。双方仓库中可能有同题材料。

- 左列保留 [CCF-A Skills 0.1.0](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab/skills/ccf-figure-table) 的既有结果。最初提示没有指定图中文字的语言，沿用先前将中文标注翻译为英文并调整排版的公开版本。
- 右列由五个新会话分别使用 FigMaster-Skill 3.5 开发版绘制。允许读取所在目录的仓库副本，副本排除了被否决的旧企鹅图，包含早期公开图。新一轮的工具更新、改稿经验和参考图在绘制后写回发布版。隔离依靠新会话、目录和任务说明。
- 本页展示图稿与修改经过。两列使用的工具版本、语言提示和修订次数不同。右列统一从 SVG 按 178 mm 版宽导出 4205 像素的 PNG。图中的场景、预测和权重只用于解释方法。


## NeRF

[方法文字](nerf/method.txt) · [CCF-A Skills](nerf/ccf-a.png) · [FigMaster-Skill](nerf/figmaster-3.5.png) · [新版 SVG](nerf/figmaster-3.5.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a1。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 生成英文论文方法框图。

工作目录为 work/action35/nerf。方法正文是目录中的 method.txt。使用本目录 repo/method-figure/SKILL.md 及所属仓库，可使用仓库资源。请独立用代码绘制新图，生图工具仅可用于单独的素材。勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.svg 和 result/final.png，图内全部用英文，不做 PPT。
```

发布时移除右下角单独的权重公式，保留体渲染色带和全部计算关系的图形表达。

## Swin Transformer

[方法文字](swin/method.txt) · [CCF-A Skills](swin/ccf-a.png) · [FigMaster-Skill](swin/figmaster-3.5.png) · [新版 SVG](swin/figmaster-3.5.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a2。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 生成英文论文方法框图。

工作目录为 work/action35/swin。方法正文是目录中的 method.txt。使用本目录 repo/method-figure/SKILL.md 及所属仓库，可使用仓库资源。请独立用代码绘制新图，生图工具仅可用于单独的素材。勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.svg 和 result/final.png，图内全部用英文，不做 PPT。
```

Agent 导出后没有追加改图指令。

## MoCo

[方法文字](moco/method.txt) · [CCF-A Skills](moco/ccf-a.png) · [FigMaster-Skill](moco/figmaster-3.5.png) · [新版 SVG](moco/figmaster-3.5.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a3。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 生成英文论文方法框图。

工作目录为 work/action35/moco。方法正文是目录中的 method.txt。使用本目录 repo/method-figure/SKILL.md 及所属仓库，可使用仓库资源。请独立用代码绘制新图，生图工具仅可用于单独的素材。勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.svg 和 result/final.png，图内全部用英文，不做 PPT。
```

本图根据下方追加指令由原 Agent 再次修订。

### 追加修改

```text
保留鱼的两种视图、两条编码路径和下面队列的结构。上方中间仍在写参数公式，右边是符号和损失公式。删去展开式，把正对、另一张鱼图及其与查询的关系直接画在比较处。用动作短句讲清查询学到什么、键编码器如何慢慢跟随。复查后覆盖原交付文件，并将本轮前的 SVG 另存在工作目录以便追溯。
```

## RAG

[方法文字](rag/method.txt) · [CCF-A Skills](rag/ccf-a.png) · [FigMaster-Skill](rag/figmaster-3.5.png) · [新版 SVG](rag/figmaster-3.5.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a4。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 生成英文论文方法框图。

工作目录为 work/action35/rag。方法正文是目录中的 method.txt。使用本目录 repo/method-figure/SKILL.md 及所属仓库，可使用仓库资源。请独立用代码绘制新图，生图工具仅可用于单独的素材。勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.svg 和 result/final.png，图内全部用英文，不做 PPT。
```

本图根据下方追加指令由原 Agent 再次修订。

### 追加修改

```text
保留船名、原始文字证据、粗细贡献路径和整句/逐词两路。下方目前还需要读乘号、加号和演算说明。去掉算术符号、算式和结果条，把词的来源、哪些证据汇合成完整船名直接画在词上。用短句说明先在何处汇合、哪个词得到哪条主要支持，弱证据仍保留。别让船的配图看起来像模型输入。复查后覆盖原交付文件，并将本轮前的 SVG 另存在工作目录以便追溯。
```

## MAE

[方法文字](mae/method.txt) · [CCF-A Skills](mae/ccf-a.png) · [FigMaster-Skill](mae/figmaster-3.5.png) · [新版 SVG](mae/figmaster-3.5.svg)

### CCF-A Skills

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a5。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

### FigMaster-Skill

```text
使用 $method-figure 生成英文论文方法框图。

工作目录为 work/action35/mae。方法正文是目录中的 method.txt。使用本目录 repo/method-figure/SKILL.md 及所属仓库，可使用仓库资源。请独立用代码绘制新图，生图工具仅可用于单独的素材。勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.svg 和 result/final.png，图内全部用英文，不做 PPT。
```

Agent 导出后没有追加改图指令。
