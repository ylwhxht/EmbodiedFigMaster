# FigMaster-Skill

## 我们的优点

**贴上方法正文，先拿到一张能和合作者讨论的初稿。** 我们把反复改图时最管用的指令写进了 Skill。用短句说明动作，拿同一个例子画出前后变化，遮住公式也能顺着图讲清流程。定下思路后，直接在 SVG 里改文字、图形和连线。[看不同版式的示例](docs/GALLERY.md)

## 我们怎么教 AI 画图

下面是我们从实际改稿里整理出的十条原文。没装 Skill 也可以直接复制给 AI。

1. 以论文题目、摘要、引言和方法正文为依据，准确理解各个创新模块的作用、输入输出及相互依赖关系。
2. 根据方法自身最合适的逻辑结构布局，不机械套用参考图的分层、分栏和模块数量。
3. 参考图主要借鉴信息密度、字体、配色、框体、嵌套层级、连线和图文结合方式。
4. 禁止使用几个大框分别放置一张简单示意图，也避免整张图只有框框、箭头、公式和对错符号。
5. 在创新发生的关键位置加入具体场景、三维物体、机器人动作、局部放大、状态变化、评分对比等示意，直观解释技术机制。
6. 每个重要框体内部都应有实质性的技术内容，尽可能通过具体案例展示输入、中间计算、条件判断和输出变化。
7. 明确展示创新位于原有架构的什么位置，解决什么问题，如何影响后续计算和决策。
8. 保持整体视觉统一，检查论文实际印刷尺寸下的可读性、连线交叉、文字重叠及图文一致性。
9. 迭代时保留已经认可的逻辑结构和视觉设计，只针对明确的问题进行优化。
10. 最终提供可编辑版本，文字、公式、框体、箭头、节点和图表均可独立修改，复杂场景和机器人采用透明背景素材。

## 消融对比

每篇论文的两位 Agent 拿到同一份方法文字，各自在新会话中用代码绘图。左边使用 [CCF-A Skills 的绘图技能](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab/skills/ccf-figure-table)，右边使用 [FigMaster-Skill 手写版](https://github.com/ylwhxht/FigMaster-Skill/tree/37c36e763cb2ee7e71109577a5692c8d8ab66b0c/method-figure)。两边都可使用各自完整仓库的资源。

点论文名看输入，点图片看英文大图。

| 方法文字 | CCF-A Skills | FigMaster-Skill 手写版 |
|---|---|---|
| [NeRF](demo/ablation/nerf/method.txt) | [![NeRF · CCF-A Skills](demo/ablation/nerf/ccf-a.png)](demo/ablation/nerf/ccf-a.png) | [![NeRF · FigMaster-Skill](demo/ablation/nerf/figmaster.png)](demo/ablation/nerf/figmaster.png) |
| [Swin Transformer](demo/ablation/swin/method.txt) | [![Swin Transformer · CCF-A Skills](demo/ablation/swin/ccf-a.png)](demo/ablation/swin/ccf-a.png) | [![Swin Transformer · FigMaster-Skill](demo/ablation/swin/figmaster.png)](demo/ablation/swin/figmaster.png) |
| [MoCo](demo/ablation/moco/method.txt) | [![MoCo · CCF-A Skills](demo/ablation/moco/ccf-a.png)](demo/ablation/moco/ccf-a.png) | [![MoCo · FigMaster-Skill](demo/ablation/moco/figmaster.png)](demo/ablation/moco/figmaster.png) |
| [RAG](demo/ablation/rag/method.txt) | [![RAG · CCF-A Skills](demo/ablation/rag/ccf-a.png)](demo/ablation/rag/ccf-a.png) | [![RAG · FigMaster-Skill](demo/ablation/rag/figmaster.png)](demo/ablation/rag/figmaster.png) |
| [MAE](demo/ablation/mae/method.txt) | [![MAE · CCF-A Skills](demo/ablation/mae/ccf-a.png)](demo/ablation/mae/ccf-a.png) | [![MAE · FigMaster-Skill](demo/ablation/mae/figmaster.png)](demo/ablation/mae/figmaster.png) |

<details>
<summary>两组实际使用的 Prompt</summary>

原始 Prompt 没有限定图内语言。发布时将八张图的中文标注译为英文，并调整了排版。以下以 NeRF 为例，其余四组只替换工作目录和对应的 method.txt。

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

复现英文版时，在两组 Prompt 中都加上这句。

> Use English for all text in the figure, including headings, labels, legends, examples, and annotations.

[查看十条完整 Prompt 和五份方法文字](demo/ablation/prompts.md)

</details>
