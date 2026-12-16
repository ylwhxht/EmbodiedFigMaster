# EmbodiedFigMaster

[English](README.en.md) · [五篇论文对比](#五篇论文两种画法) · [我们的优点](#我们的优点) · [十二条绘图原则](#我们怎么教-ai-画图) · [安装](docs/INSTALL.md) · [可编辑示例](#可编辑示例) · [Skill 原文](embodied-figmaster/SKILL.md)

**把具身智能论文画成可编辑的英文方法图，让读者看清机器人观察到了什么、为什么行动、行动后有什么变化。**

## 五篇论文，两种画法

每组共用同一任务和场景素材。上图用 [CCF-A-Skills](https://github.com/mikubaka88/CCFA-Skills) 的 `ccf-figure-table` 展开模型架构与计算过程，下图用 **EmbodiedFigMaster** 展示机器人如何感知、决策和行动。点击图片查看高清原图。

<p align="center">
  <a href="docs/comparison/00-Cover.png"><img src="docs/comparison/00-Cover.png" width="400" alt="封面 · OpenVLA 动作解码局部对照"></a>
  <a href="docs/comparison/01-pi05.png"><img src="docs/comparison/01-pi05.png" width="400" alt="π0.5 · 从选择子任务到拿起杯子"></a>
</p>

<p align="center">
  <a href="docs/comparison/02-OpenVLA.png"><img src="docs/comparison/02-OpenVLA.png" width="400" alt="OpenVLA · 从动作词元到夹爪下降"></a>
  <a href="docs/comparison/03-GR00T-N1.png"><img src="docs/comparison/03-GR00T-N1.png" width="400" alt="GR00T N1 · 区分四次更新与十六步抓取动作"></a>
</p>

<p align="center">
  <a href="docs/comparison/04-Diffusion-Policy.png"><img src="docs/comparison/04-Diffusion-Policy.png" width="400" alt="Diffusion Policy · 预测十六步，执行八步再观察"></a>
  <a href="docs/comparison/05-VoxPoser.png"><img src="docs/comparison/05-VoxPoser.png" width="400" alt="VoxPoser · 规划绕开花瓶、靠近抽屉把手的路径"></a>
</p>

## 我们的优点

我们把多轮论文改图中积累的经验，整理成一套不同 Agent 都能独立使用的绘图方法。

- **用视觉范例教画风。** Agent 动笔前先看两幅独立的局部图解，学习字体、配色、框体嵌套、素材精度，以及实景、插画和技术标注如何配合。[查看教学范例](embodied-figmaster/references/visual-design.md)
- **把技术机制转成具体画法。** 用视锥和投影解释空间关系，用对齐的图块和叠片展示特征融合，用姿态与轨迹表现动作，用时间轴和前后对照讲清预测与状态更新。[查看机制画法](embodied-figmaster/references/decisions.md)
- **让每个核心模块都能独立读懂。** 略读模块名、功能短句和主箭头就能把握全局。单看一个核心模块，也能看清输入、判断依据、操作和结果。
- **统一视觉风格，保留构图自由。** 按论文中真实的依赖关系安排主线、分支、局部放大和反馈。由创新重点决定画面重心，不预设任务栏、模块数量或分栏方式。
- **用独立出图和盲读验收。** 我们让新会话里的 Agent 只凭 Skill 和论文文字出图。成稿与范图等宽对照，逐个检查核心局部、去字图和灰度图，再请没读过论文的 Agent 只看图复述方法。发现误读后，改进通用规则，换新会话复测。[查看验证方法](CONTRIBUTING.md#独立出图验证)

交付包含分组 SVG、矢量 PDF 和高清 PNG，方便合作者直接在图稿上修改。

## 我们怎么教 AI 画图

我们把多轮改稿和两轮独立盲测中发现的问题，整理成下面十二条绘图要求。没装 Skill 也可以把它们和论文正文一起发给 AI。

**设计优先级**　技术准确性 ＞ 核心创新能否看懂 ＞ 构图与版面适配 ＞ 素材品质和视觉层次 ＞ 次要细节的完整性

1. **先找出创新改变的那一步。** 读题目、摘要、引言和方法正文，找出原方法在什么条件下遇到困难，新机制插在哪里、改变了什么、谁会用到结果。分清训练与推理、本轮读取与下一轮更新。省略缺乏依据的细节。
2. **让同一张图经得起略读和细读。** 用模块名定位，用紧邻的动宾短句概括作用。只读标题和主箭头就能复述方法，进入任一核心模块又能看清判断依据。选一个能暴露原方法局限的案例，贯穿相关模块。
3. **向范图学画风，让论文决定构图。** 动笔前打开范图，观察字体、配色、线条、框体嵌套、素材精度和图文比例。按实际依赖选择局部放大、并行对照、分支或闭环，不固定任务标题的位置、模块数和分栏。新图默认 16∶9 横向，另有尺寸要求或已有认可稿时以其为准。
4. **用空间表达归属。** 相关的物件、操作和标注靠近、对齐，组间留出走线通道。需要强调范围时再加浅底和描边，让每层嵌套都能说明内部操作属于哪个模块。去掉底色后，读者仍应看得出哪些元素属于一组。
5. **把篇幅留给最难推断的过程。** 通用网络和预处理用短名或熟悉的形状带过。把读者最想追问的中间操作放大，给它安排特写、对照和必要的细节。直接比较时保持同尺度，其他步骤按重要性分配空间。
6. **让每个核心模块都能独立读懂。** 画出操作对象、输入状态、可见依据、中间操作和结果，再把结果接到下游。试着换掉案例，如果只需换首尾照片，中间图形完全不动，就检查是否漏画了决定结果的证据。
7. **按镜头制作场景和动作。** 先做能看清关键关系的取景，再以它为参照生成透明物件和不同姿态。保持造型、材质、光影与比例一致，用视线、关节姿态和接触位置表现动作。把路径、框选与文字留在矢量层，标明合成示意，实测数值和标定关系须有数据依据。
8. **给不同机制选择不同画法。** 空间关系用俯视图、视锥或投影，特征融合用对齐的图块与叠片，动作变化用原位轮廓和轨迹。多次预测按执行时刻对齐，状态更新在同一位置对照前后。公式只辅助说明运算，避免让读者靠表格和逐行分数推断流程。
9. **从动作沿箭头反查输入。** 整组参与计算时从共用括号引出，只取一项就从该项引出。分支标明触发条件，双向连线分别标明传递物，反馈接到下一轮真正读取它的位置。局部放大用无箭头引线，标清作者选取的示意区域，避免被误认成模型的检测或注意力输出。
10. **统一字体，让短标签消除歧义。** 图内默认英文。插画优先用 Comic Sans MS 或 Comic Neue，密集排字可选 Arial 或 Times New Roman。正文近黑，少量标题着色，用明暗区分主次。少用 “One …”“Two …” 反复点数。在符号首次出现处说清动作分量、预测轮次、执行时刻和权重方向。
11. **用成稿检验读者能否看懂。** 缩至 25% 看主线，与范图等宽对照，再单看核心局部。隐藏文字、公式与分数，检查能否看出变化及其原因。转为灰度检查主次，按印刷尺寸查裁切、文字重叠、连线交叉和缺字。请没读过论文的人或独立 Agent 只看图复述方法，记录第一处误读。
12. **保留认可的设计，按模块返修和交付。** 针对误读修改对应局部，重查相邻连线、标注和裁切。交付高清 PNG、保留文字与矢量线条的 PDF 和分组源文件。文字、公式、框、箭头、节点和图表各自可改，复杂素材可替换。实际改字、移动节点，保存后重开验证。

## 开始使用

从[当前源码](https://github.com/ylwhxht/EmbodiedFigMaster/archive/refs/heads/main.zip)解压后的仓库根目录运行以下命令。

```sh
python tools/install.py --dest "~/.agents/skills" --apply
```

在新会话中调用 `$embodied-figmaster`，附上论文或方法正文。也可直接复制仓库里的 [embodied-figmaster](embodied-figmaster/SKILL.md) 文件夹。其他安装位置和可选依赖见[安装说明](docs/INSTALL.md)。

```text
用 $embodied-figmaster 为下面的方法画一张英文论文系统图。
沿着机器人的实际任务组织主线，重点展开改变决策的观测和判断依据。
只使用论文正文，屏蔽原论文的图片和图注。交付可编辑 SVG、PDF 和高清 PNG。
```

## 可编辑示例

[![机器人载货后无法通过较窄的 A 通道，改走 B 通道](docs/clearance.png)](docs/clearance.svg)

[可编辑 SVG](docs/clearance.svg) · [示例源码](embodied-figmaster/scripts/illustrated.py) · [复现与导出](docs/INSTALL.md#复现示例)

## 场景和机器人怎么做

<p align="center">
  <img src="embodied-figmaster/references/both.jpg" height="136" alt="室内取景，蓝色扶手椅与落地灯">
  <img src="embodied-figmaster/references/chair.png" height="126" alt="单独提取的目标椅">
  <img src="embodied-figmaster/references/explore.png" height="135" alt="机器人查看地图并寻找目标">
  <img src="embodied-figmaster/references/move.png" height="135" alt="机器人指向前进方向">
</p>

先确定要解释的空间关系和动作，再按需制作场景与透明素材。文字、箭头、节点和技术标记单独编辑，复杂素材可独立替换。

[制作与返修](embodied-figmaster/references/art-direction.md) · [素材提示词](embodied-figmaster/references/asset-prompts.md) · [构图拆解](embodied-figmaster/references/plates.md)

[MIT](LICENSE) · [参与维护](CONTRIBUTING.md) · [版本记录](CHANGELOG.md)
