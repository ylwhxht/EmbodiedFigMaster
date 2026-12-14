# FigMaster-Skill

## Why use FigMaster?

**Bring a first draft to your next research discussion.** We turned our most useful revision requests into a skill that follows one example through a key change. Short action labels and visible changes let readers follow the method even with equations hidden. Edit the labels, shapes and arrows directly in the SVG. [Explore different figure layouts](docs/GALLERY.md)

## How we teach AI to draw

These ten instructions grew out of our own revisions. You can copy them into a prompt without installing the skill.

1. Read the title, abstract, introduction and method. Check the purpose, inputs, outputs and dependencies of each contribution.
2. Let those dependencies determine the layout. Choose the number of layers and columns yourself.
3. Borrow density, typography, colors, nesting, linework and the way an illustration meets its label from the reference.
4. Avoid one generic picture per large box. A page full of arrows, equations and check marks can obscure the mechanism just as easily.
5. Show the actual change where it happens. A camera angle, an action, a close-up or a score reversal can explain a difficult step.
6. Give each important region a concrete input, operation, condition and observable result where appropriate.
7. Show where a new operation enters the existing architecture, what problem it addresses and what changes downstream.
8. Check type size, intersections, overlap and agreement with the paper at the intended print width.
9. Keep the parts of the previous revision that already work. Fix the specific misunderstanding.
10. Deliver editable text, equations, containers, arrows, nodes and charts. Keep complex objects and characters on separate transparent layers.

## Ablation comparison

Two agents received identical method text for each paper and drew their figures in code in separate sessions. The left column uses [CCF-A Skills](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab/skills/ccf-figure-table). The right column uses [FigMaster-Skill in its handwritten style](https://github.com/ylwhxht/FigMaster-Skill/tree/37c36e763cb2ee7e71109577a5692c8d8ab66b0c/method-figure). Each agent could use its skill's entire repository.

Select a paper for the input text or an image for the full figure.

| Input | CCF-A Skills | FigMaster-Skill · Handwritten |
|---|---|---|
| [NeRF](demo/ablation/nerf/method.txt) | [![NeRF · CCF-A Skills](demo/ablation/nerf/ccf-a.png)](demo/ablation/nerf/ccf-a.png) | [![NeRF · FigMaster-Skill](demo/ablation/nerf/figmaster.png)](demo/ablation/nerf/figmaster.png) |
| [Swin Transformer](demo/ablation/swin/method.txt) | [![Swin Transformer · CCF-A Skills](demo/ablation/swin/ccf-a.png)](demo/ablation/swin/ccf-a.png) | [![Swin Transformer · FigMaster-Skill](demo/ablation/swin/figmaster.png)](demo/ablation/swin/figmaster.png) |
| [MoCo](demo/ablation/moco/method.txt) | [![MoCo · CCF-A Skills](demo/ablation/moco/ccf-a.png)](demo/ablation/moco/ccf-a.png) | [![MoCo · FigMaster-Skill](demo/ablation/moco/figmaster.png)](demo/ablation/moco/figmaster.png) |
| [RAG](demo/ablation/rag/method.txt) | [![RAG · CCF-A Skills](demo/ablation/rag/ccf-a.png)](demo/ablation/rag/ccf-a.png) | [![RAG · FigMaster-Skill](demo/ablation/rag/figmaster.png)](demo/ablation/rag/figmaster.png) |
| [MAE](demo/ablation/mae/method.txt) | [![MAE · CCF-A Skills](demo/ablation/mae/ccf-a.png)](demo/ablation/mae/ccf-a.png) | [![MAE · FigMaster-Skill](demo/ablation/mae/figmaster.png)](demo/ablation/mae/figmaster.png) |

<details>
<summary>Prompts for both skills</summary>

Neither prompt specified a language. The published figures include English translations and spacing adjustments for eight diagrams originally labeled in Chinese. The NeRF pair is shown below. The other four pairs used the same wording with their own working directories.

**CCF-A Skills**

```text
使用 $ccf-figure-table 生成论文方法框图。

工作目录为 work/duo/a1。方法正文是目录中的 method.txt。只使用本目录 repo/skills/ccf-figure-table/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

**FigMaster-Skill**

```text
使用 $method-figure 的手写版生成论文方法框图。

工作目录为 work/duo/b1。方法正文是目录中的 method.txt。只使用本目录 repo/method-figure/SKILL.md 及所属完整仓库，仓库资源均可使用。用代码画整图，生图工具仅可用于单独的素材。独立完成，勿查看其他任务、会话或联网找图。只在本目录写文件，交付 result/final.png 和绘图源文件，不做 PPT。
```

For an English figure, add this sentence to both prompts.

> Use English for all text in the figure, including headings, labels, legends, examples, and annotations.

[All ten prompts and five inputs](demo/ablation/prompts.md)

</details>
