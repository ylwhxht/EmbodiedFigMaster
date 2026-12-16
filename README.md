# FigMaster-Skill

## 我们的优点

**给一段方法正文，先拿到一张可以和合作者讨论、也能直接动手改的图。** 例如，两只企鹅挤在一起，为什么一种筛选方法会漏掉后面那只，另一种却能保留它的检测框？[看检测框怎样变化](demo/nms-flow/selection.svg)，沿斜纹找到重叠的部分，再看哪个框消失、哪个退到后面。图里的文字、框和箭头都能单独改。[更多画法](docs/GALLERY.md)

画具身智能论文时，用 [`$embodied-figmaster`](embodied-figmaster/SKILL.md) 把机器人看到了什么、为什么改道或重新抓取画在同一条决策路径上。[独立安装](docs/INSTALL.md)后即可调用。通用方法图仍用 `$method-figure`。

## 我们怎么教 AI 画图

我们把实际改稿时反复用到的判断整理成下面十条。这是修订版，没装 Skill 也可以直接复制给 AI。

1. 读论文题目、摘要、引言和方法正文，弄清原方法在哪里遇到困难。逐个核对创新模块接收什么、改变什么、把结果交给谁，分清训练和推理。
2. 让方法的依赖关系决定构图。多模块可在上方用缩写串起主线，下方同名展开关键操作。单点创新就地放大，对比方法共用输入和视角，反馈连回真正被更新的对象。
3. 从参考图学习信息密度、字体、配色、框体层级、连线和图文配合。重新推导本图需要的分支、模块数量与空间关系，保留有技术含义的结构。
4. 选一个能让两种做法产生可见差异的具体案例。让读者凭位置、外形或标记认出同一个物体、词、图块或候选，一路跟到结果。区分原理示意和论文实测。
5. 把最值得画的局部留给创新本身。画出机器人换位后露出的目标、移窗后刚能相连的两个位置，或被撤掉的检测框。场景只出现在输入和输出两端，中间仍靠查表，就重画中间。
6. 在每个关键位置画清操作前的状态、触发条件、实际变化和下游后果。把动作短句贴着变化写，分支旁说明何时走这条路。删掉只有标题、装饰图标或一句结论的大框。
7. 禁止用表格、逐行分数条、算式链或对错符号代替技术过程。数值先在图外核算，必要的尺寸和阈值贴近对象。遮住表格、算式、分数和图注后，仍须能沿图解释为什么这一步改变了下一步。
8. 图内默认用英文，同一张图统一主字体。密集标签可用 Arial，传统论文可用 Times New Roman，少字插图可用圆润手写体。正文近黑，少数标题用强调色。用留白、浅底或细边分组，按实际栏宽检查字号、交叉、遮挡和图文一致性。
9. 每轮保留已认可的结构、素材和视觉设计，先指出读者在哪一步看不懂，再修改对应局部及其受影响的连线。用同一案例复查，确认原有信息没有丢失。
10. 交付可编辑源图和高清预览。文字、公式、框体、箭头、节点和图表能独立修改，复杂场景和机器人用可替换的透明素材。实际改一个标签、移动一个节点，保存重开后检查。

## 消融对比

五篇论文，两边使用相同的方法文字。左列沿用 [CCF-A Skills](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab/skills/ccf-figure-table) 的历史英文图，右列由独立 Agent 用 [FigMaster-Skill 3.5 开发版](method-figure/SKILL.md) 重画。两边的版本和改稿轮次有差异，具体见[两组 Prompt 与修改记录](demo/ablation/comparison.md)。

点论文名看输入，点图放大，点 SVG 或 JS 取源文件。

| **CCF-A Skills** | **FigMaster-Skill的对比** |
| ---------------- | ---------------------- |
| [**NeRF**](demo/ablation/nerf/method.txt) · [SVG](demo/ablation/nerf/ccf-a.svg)<br>[![NeRF · CCF-A Skills](demo/ablation/nerf/ccf-a.png)](demo/ablation/nerf/ccf-a.png) | [**NeRF**](demo/ablation/nerf/method.txt) · [SVG](demo/ablation/nerf/figmaster-3.5.svg)<br>[![NeRF · FigMaster-Skill](demo/ablation/nerf/figmaster-3.5.png)](demo/ablation/nerf/figmaster-3.5.png) |
| [**Swin Transformer**](demo/ablation/swin/method.txt) · [SVG](demo/ablation/swin/ccf-a.svg)<br>[![Swin Transformer · CCF-A Skills](demo/ablation/swin/ccf-a.png)](demo/ablation/swin/ccf-a.png) | [**Swin Transformer**](demo/ablation/swin/method.txt) · [SVG](demo/ablation/swin/figmaster-3.5.svg)<br>[![Swin Transformer · FigMaster-Skill](demo/ablation/swin/figmaster-3.5.png)](demo/ablation/swin/figmaster-3.5.png) |
| [**MoCo**](demo/ablation/moco/method.txt) · [JS](demo/ablation/moco/ccf-a.cjs)<br>[![MoCo · CCF-A Skills](demo/ablation/moco/ccf-a.png)](demo/ablation/moco/ccf-a.png) | [**MoCo**](demo/ablation/moco/method.txt) · [SVG](demo/ablation/moco/figmaster-3.5.svg)<br>[![MoCo · FigMaster-Skill](demo/ablation/moco/figmaster-3.5.png)](demo/ablation/moco/figmaster-3.5.png) |
| [**RAG**](demo/ablation/rag/method.txt) · [SVG](demo/ablation/rag/ccf-a.svg)<br>[![RAG · CCF-A Skills](demo/ablation/rag/ccf-a.png)](demo/ablation/rag/ccf-a.png) | [**RAG**](demo/ablation/rag/method.txt) · [SVG](demo/ablation/rag/figmaster-3.5.svg)<br>[![RAG · FigMaster-Skill](demo/ablation/rag/figmaster-3.5.png)](demo/ablation/rag/figmaster-3.5.png) |
| [**MAE**](demo/ablation/mae/method.txt) · [SVG](demo/ablation/mae/ccf-a.svg)<br>[![MAE · CCF-A Skills](demo/ablation/mae/ccf-a.png)](demo/ablation/mae/ccf-a.png) | [**MAE**](demo/ablation/mae/method.txt) · [SVG](demo/ablation/mae/figmaster-3.5.svg)<br>[![MAE · FigMaster-Skill](demo/ablation/mae/figmaster-3.5.png)](demo/ablation/mae/figmaster-3.5.png) |
