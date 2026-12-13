# FigMaster-Skill

**一组论文图，来回改了 14 轮。我们把最管用的改图指令公开了。**

[直接复制十条要求](#我们怎么教-ai-画图) · [五组论文方法图](#五组论文方法图) · [安装](#安装) · [English](README.en.md)

> 要求就是清晰的逻辑线+中间关键部分的具象示意，不能只有几个大框里面分别一个示意

这是我们当时给 AI 的原话。

那组图里，机器人要找一张**有红靠垫、朝着窗户的沙发**。第一眼看见沙发和靠垫了。能停吗？

不能。机器人还没看见窗户在哪儿。

我们试过把房间画得更大，也试过把判断条件排成三栏。一个看得清环境，一个看得清步骤。可读者还是得自己猜，机器人为什么要绕过去再看一眼。

最后，图里保留了完整的场景图，只放大那张沙发所在的节点。把两次观察并排放，沙发没变，靠垫没变，只有“朝向窗户”从未知变成了有证据支持。**这一个变化，解释了机器人为什么要换个位置看，也解释了它凭什么开始考虑停下。**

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

## 五组论文方法图

每组两名绘图者在独立新会话中收到完全相同的方法文字。两边均未提供图片、论文链接或指定画风。使用 Skill 的一方额外加载了去掉样图和案例索引的 FigMaster-Skill 3.2.0。

点论文名看方法文字，点图片看原图。

| 方法文字 | 无 Skill | 使用 FigMaster-Skill |
|---|---|---|
| [NeRF](demo/text-only/nerf/method.txt) | [![NeRF · 无 Skill](demo/text-only/nerf/without-skill.png)](demo/text-only/nerf/without-skill.png) | [![NeRF · 使用 FigMaster-Skill](demo/text-only/nerf/with-skill.png)](demo/text-only/nerf/with-skill.png) |
| [Swin Transformer](demo/text-only/swin/method.txt) | [![Swin Transformer · 无 Skill](demo/text-only/swin/without-skill.png)](demo/text-only/swin/without-skill.png) | [![Swin Transformer · 使用 FigMaster-Skill](demo/text-only/swin/with-skill.png)](demo/text-only/swin/with-skill.png) |
| [MoCo](demo/text-only/moco/method.txt) | [![MoCo · 无 Skill](demo/text-only/moco/without-skill.png)](demo/text-only/moco/without-skill.png) | [![MoCo · 使用 FigMaster-Skill](demo/text-only/moco/with-skill.png)](demo/text-only/moco/with-skill.png) |
| [RAG](demo/text-only/rag/method.txt) | [![RAG · 无 Skill](demo/text-only/rag/without-skill.png)](demo/text-only/rag/without-skill.png) | [![RAG · 使用 FigMaster-Skill](demo/text-only/rag/with-skill.png)](demo/text-only/rag/with-skill.png) |
| [MAE](demo/text-only/mae/method.txt) | [![MAE · 无 Skill](demo/text-only/mae/without-skill.png)](demo/text-only/mae/without-skill.png) | [![MAE · 使用 FigMaster-Skill](demo/text-only/mae/with-skill.png)](demo/text-only/mae/with-skill.png) |

[十张图的可编辑 SVG](demo/text-only/README.md) · [带图片输入的流程示例 · MAE 狐狸图](demo/mae/README.md) · [更多论文图](docs/GALLERY.md)

## 下一轮，别只说“再详细点”

第四版补了场景和动作，第三版里原本清楚的计算关系却变淡了。后来我们每次改图都会先点名**哪一版的哪一部分要留下**。下面四段是当时整理的改图指令，替换方括号就能用。

> 以［版本］为底稿，保留［已经认可的逻辑、布局或风格］。以论文题目、摘要和引言中的贡献为依据，核对方法正文。本轮只解决［读者无法回答的具体问题］。
>
> 请沿着［同一候选对象或具体任务］，画清输入、判断条件、中间状态、输出与反馈。把［创新机制］标在它实际作用的位置，局部放大［两个时刻或多个候选］，让读者看出为什么从［结果 A］变为［结果 B］。每个示意图都应解释一条判断或数据变化。
>
> 参考图仅借鉴信息密度、字体、框体层级和连线。按本方法的依赖关系布局。保留必要的公式和条件，用场景、遮挡、评分条或动作说明其中最难读懂的一步。
>
> 按实际论文栏宽检查文字与箭头，说明每条回线更新了什么。标明原理示意，区分实验记录。交付时列出本轮保留了什么、改了什么，以及读者现在能回答哪个问题。

## 安装

[下载当前源码](https://github.com/ylwhxht/FigMaster-Skill/archive/refs/heads/main.zip)，解压后将 `method-figure/` 放进 Codex 的 `~/.agents/skills/` 或 Claude Code 的 `~/.claude/skills/`。已有旧版请看[升级和备份](docs/INSTALL.md)。

仓库改名了，调用名仍是 `$method-figure`。在新会话里附上论文，试试这句话。

> 用 $method-figure 画这篇论文的总图。选一个例子，让我从图上看出这一步为什么改变了后面的判断。按 178 mm 宽检查，给我 SVG 和 PNG。

默认交付 **可编辑 SVG 和 PNG**。可以[改一张现成的图](demo/decoder-mask/decoder-mask.svg)，也可以用[离线编辑器](method-figure/references/assets.md)移动节点、修改公式下标或替换图片。确实需要 PPT 时再指定，要求 AI 把文字、公式、连接线和图表做成能逐项修改的对象。复杂场景和机器人保留为单独的透明图片。

[技能正文](method-figure/SKILL.md) · [改图原文](method-figure/references/principles.md) · [复核记录](evaluation/README.md) · [更新日志](CHANGELOG.md) · [MIT](LICENSE)

绘图方法来自团队的实际改稿。仓库组织参考了 [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)。
