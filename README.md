# EmbodiedFigMaster

[English](README.en.md) · [下载 Skill 1.4.0](https://github.com/ylwhxht/EmbodiedFigMaster/releases/download/v1.4.0/embodied-figmaster-1.4.0.zip) · [Prompt 示例](#prompt-示例) · [方法图对比](#方法图对比) · [我们的优点](#我们的优点) · [十二条绘图原则](#我们怎么教-ai-画图) · [安装](docs/INSTALL.md) · [可编辑示例](#可编辑示例) · [Skill 原文](embodied-figmaster/SKILL.md)

**把具身智能论文画成可编辑的英文方法图，让读者看清机器人观察到了什么、为什么行动、行动后有什么变化。**

## 方法图对比

每组用同一个任务和同一组场景素材。上图为 **EmbodiedFigMaster 1.4.0** 的复测原图，下图用 [CCF-A-Skills](https://github.com/mikubaka88/CCFA-Skills) 的 `ccf-figure-table` 绘制。点击图片查看高清原图。

[SuperNav](#supernav)　·　[ACT](#act)　·　[OpenVLA](#openvla)

### SuperNav

**EmbodiedFigMaster**　机器人先选中红沙发上的橙点。玻璃挡住了去路，它又选了门口的绿点。

[![SuperNav · EmbodiedFigMaster · 玻璃后的红沙发和门口的两个导航落点](docs/comparison/supernav/embodiedfigmaster.png)](docs/comparison/supernav/embodiedfigmaster.png)

**CCF-A-Skills**　下方的反馈回路展示了机器人受阻后如何重新选择视图和落点。

[![SuperNav · CCF-A-Skills · 视图选择、运动执行与受阻反馈](docs/comparison/supernav/ccf-a-skills.png)](docs/comparison/supernav/ccf-a-skills.png)

### ACT

**EmbodiedFigMaster**　橙色行里，三次预测的右腕姿态都对应时刻 *t*。右图中，左手扶稳遥控器，右手压入电池。

[![ACT · EmbodiedFigMaster · 双臂安装电池，橙色行对齐同一时刻的右腕姿态](docs/comparison/act/embodiedfigmaster.png)](docs/comparison/act/embodiedfigmaster.png)

**CCF-A-Skills**　橙色列里是对时刻 *t* 的三次预测。对照右侧的权重可以看到，越早做出的预测，权重越大。

[![ACT · CCF-A-Skills · 动作序列中的橙色列与时间集成权重](docs/comparison/act/ccf-a-skills.png)](docs/comparison/act/ccf-a-skills.png)

### OpenVLA

**EmbodiedFigMaster**　桌面和夹爪的起点相同。指令要求拿茄子时，夹爪往左移。换成红瓶，夹爪就往右移。

[![OpenVLA · EmbodiedFigMaster · 同一桌面上，夹爪向左取茄子或向右取红瓶](docs/comparison/openvla/embodiedfigmaster.png)](docs/comparison/openvla/embodiedfigmaster.png)

**CCF-A-Skills**　两条指令共用同一组视觉特征。在这个例子里，横向动作词元 *k* 对应向左移，*m* 对应向右移。

[![OpenVLA · CCF-A-Skills · 共享视觉编码和两条指令的横向动作解码](docs/comparison/openvla/ccf-a-skills.png)](docs/comparison/openvla/ccf-a-skills.png)

## 我们的优点

我们把多轮论文改图中积累的经验，整理成一套不同 Agent 都能独立使用的绘图方法。

- **用视觉范例教画风。** Agent 动笔前先看两幅独立的局部图解，学习字体、配色、框体嵌套、素材精度，以及实景、插画和技术标注如何配合。[查看教学范例](embodied-figmaster/references/visual-design.md)
- **把技术机制转成具体画法。** 用视锥和投影解释空间关系，用对齐的图块和叠片展示特征融合，用姿态与轨迹表现动作，用时间轴和前后对照讲清预测与状态更新。[查看机制画法](embodied-figmaster/references/decisions.md)
- **让每个核心模块都能独立读懂。** 略读模块名、功能短句和主箭头就能把握全局。单看一个核心模块，也能看清输入、判断依据、操作和结果。
- **统一视觉风格，保留构图自由。** 按论文中真实的依赖关系安排主线、分支、局部放大和反馈。由创新重点决定画面重心，不预设任务栏、模块数量或分栏方式。
- **用独立出图和盲读验收。** 我们让新会话里的 Agent 只凭 Skill 和论文文字出图。成稿与范图等宽对照，逐个检查核心局部、去字图和灰度图，再请没读过论文的 Agent 只看图复述方法。发现误读后，改进通用规则，换新会话复测。[查看验证方法](CONTRIBUTING.md#独立出图验证)

交付包含分组 SVG、矢量 PDF 和高清 PNG，方便合作者直接在图稿上修改。

## 我们怎么教 AI 画图

下面这十二点是我们在改图和两轮盲测中总结出来的。没装 Skill 也可以把它们和论文正文一起发给 AI。

画方法图时，我们最在意的是方法有没有画对，读者能不能看懂论文的创新点。之后再考虑怎么安排版面，哪些地方值得画得更精细。篇幅有限时，有些次要细节可以留在正文里。

1. **从图里应该能看出这篇论文在原有方法的基础上改进了什么。** 结合题目、摘要、引言和方法正文，弄清楚原来的方法在什么情况下会遇到问题，论文为此改了哪一步，这一步的结果又会影响后面哪个模块。训练和推理要分开看。比如机器人执行完动作才得到的新观测，不能拿来解释它刚才为什么这样做。论文里没交代的细节也不要自行补上。
2. **方法图的组织结构应该便于分层阅读。** 读者只看各个子模块的名称和旁边一句简短的概括，就能大致了解整个方法。如果对某个子模块感兴趣，再仔细看这个模块内部的图，就能进一步了解这一步具体是怎么做的。前后相关的几个模块尽量用同一个例子，方便读者跟着看下去。
3. **框图的布局应该根据方法本身来定。** 有些方法可以在上面用几个模块的缩写串起主流程，下面再把其中一两个模块展开。有些方法更适合把两条分支并排画，方便对照。参考别人的图时，主要看字体、配色、框体嵌套、素材的精细程度和图文搭配。至于分几栏、任务写在哪儿，都可以根据自己的方法调整。新图一般用 16∶9 横版，有版面要求或已认可的原稿时，按相应的尺寸和构图来画。
4. **图里的信息在空间上应该有明显的聚类。** 同一个子模块里的图形、文字和标注靠得近一些，各个子模块之间留出一定的空白。即使去掉底色和边框，读者也应该能看出哪些内容属于同一组。如果各种组件均匀地铺满了整张图，就很难做到前面提到的分层阅读。
5. **方法的核心创新应该尽量画得具象，常规流程则可以简化。** 像图像预处理这类大家都熟悉的步骤，可以合并起来，用一个简单的形状或图标加上名字表示。省出来的地方正好可以把创新模块里的具体操作展开画。除了需要逐项对照的内容，没必要给每一步都分配同样大的框。
6. **每个核心模块单独拿出来，也应该能把这一部分的方法讲清楚。** 比如机器人要选一个能看清椅子的位置，只圈出它选中的位置，读者还是不知道它为什么这么选。可以在俯视图上画出两个候选位置的视线，旁边放上从这两个位置看到的画面。这样一对比就很清楚了，离椅子近的位置恰好有盆绿植挡着，往旁边挪一点反倒能看到更多的椅面。
7. **复杂场景和机器人可以按图里实际需要的角度和动作来制作。** 比如画机械臂拿杯子，夹爪从哪个方向靠近、夹在杯子的什么位置都得看清，整个房间倒不必完整地建模。可以先做好场景，再参照它制作透明背景的物件和不同姿态的机器人，保持外观、比例和光影一致。合成场景要注明是示意图，实测尺寸和相机标定要有数据依据。
8. **用什么图形来表示一个操作，取决于想让读者看懂什么。** 讲遮挡可以在俯视图上画出视线，讲特征融合可以把相互对应的图块对齐，比较前后几次预测则要把同一执行时刻的动作放在一起。动作的变化可以用前后两个姿态配合轨迹来画，涉及计算的地方辅以简短的数学符号。尽量避免让读者靠推公式、逐行看评分表来理解流程。
9. **无论是子模块内部，还是各个子模块之间，都应该有严谨的逻辑关系。** 模块里不应该孤零零地放着一句注释，让读者去猜它解释的是哪幅图、哪个动作。模块之间用箭头说明信息是怎么传递的。比如从几张候选图里选了一张送给下一个模块，箭头就应该从选中的那张图引出。分支要说明触发条件，反馈要连到下一轮实际用到这条信息的地方。
10. **同一张图里的字体和配色应该统一，不同的图可以有不同的风格。** 图内默认用英文。插画多、文字少时可以用 Comic Sans MS 或 Comic Neue，文字较多时可以用 Arial 或 Times New Roman。正文以黑色或近黑色为主，少数重要标题用彩色，边框的深浅可以随底色调整。少用“One…”“Two…”这类笼统的说法。比如图里标了个数字，读者应该能分清它指的是预测了几次，还是每次预测几步。
11. **熟悉论文的人看图时，很容易自己补上图里没画出来的过程。** 可以请没读过论文的人或独立的 Agent 只看图讲一遍，听听从哪一步开始理解得和原文不一样。图缩到 25% 还能看清主流程吗？遮住文字、公式和分数，能看出核心模块里发生了什么变化吗？转成灰度后，重点还明显吗？有范图时把两张图放到一样宽再比较，最后按论文实际尺寸检查裁切、连线交叉、文字重叠和缺字。
12. **源文件应该方便作者和合作者接着改图。** 按模块分组后，文字、公式、框、箭头、节点和图表仍然要能单独修改，场景和机器人也能单独替换。改稿时保留已经认可的部分，局部改完再看附近的连线、标注和裁切有没有受影响。交付前可以试着改几个字、移动一个节点，保存后重新打开检查。除了源文件，还应提供高清 PNG 和保留文字与矢量线条的 PDF。

## 开始使用

[下载 EmbodiedFigMaster 1.4.0 安装包](https://github.com/ylwhxht/EmbodiedFigMaster/releases/download/v1.4.0/embodied-figmaster-1.4.0.zip)。解压后把整个 `embodied-figmaster` 文件夹放进 `~/.agents/skills/`。打开新会话，附上论文，输入 `$embodied-figmaster` 和[绘图要求](#prompt-示例)。

**已经装过旧版？** 从[当前源码](https://github.com/ylwhxht/EmbodiedFigMaster/archive/refs/heads/main.zip)解压后的仓库根目录运行下面的命令。把路径换成原来安装 Skill 的目录，安装器会先备份旧版。

```sh
python tools/install.py --dest "~/.agents/skills" --upgrade --apply
```

如果画风和示例相差很大，可以先确认 Agent 读到的是 1.4.0，并且真的打开了下面两张小样。只有 `SKILL.md` 一个文件会缺少小样、画法说明和导出工具。其他安装位置、字体和导出环境见[安装说明](docs/INSTALL.md)。

## Prompt 示例

新开一个会话，附上一篇论文的 PDF 或粘贴论文正文，然后复制下面这段。想画出示例里的场景和动作细节，Agent 需要能查看图片、制作独立素材和导出矢量图。Skill 已经带了[外观与身份](embodied-figmaster/references/landmark.png)和[触觉与纠偏](embodied-figmaster/references/contact.png)，无需另外上传。

```text
请用 $embodied-figmaster 为我提供的论文画一张英文方法总图，横版 16∶9。
只读题目、摘要、引言和方法正文，跳过原论文的图片和图注。

动笔前请用看图工具打开 Skill 的 references/landmark.png 和 references/contact.png。
请参考两幅小样的字体、配色、线条、素材精细程度，以及实景、特写和标注的搭配。
根据论文决定整张图怎么排、分几个模块。不要直接复用小样里的素材。

从论文里挑一个能说明方法的具体任务。读者只看模块名和一句简短说明，就应该能看懂大致流程。
先画最难讲清楚的那一步，看看读者能不能从图里看出机器人为什么这样做，再画整图。
把判断时能看到的东西、比较或计算的过程、最后做出的动作画在相应的模块里。
常规网络可以用名字带过。区分训练和执行，图注里说明哪些场景和动作是示意。

先用图像工具做好场景，参照这个场景分别制作透明背景的物件和机器人姿态，再用矢量工具排版。
插画为主时可用 Comic Sans MS 或 Comic Neue。全图统一字体，正文近黑，少量标题着色。
文字、箭头、轨迹和节点要能单独编辑。不要直接生成一整张带字的位图。
导出后实际打开看一遍。遮住公式和分数还能看懂关键变化吗？缩小后还能顺着箭头读下去吗？
有问题先改，再交付高清 PNG、矢量 PDF、分组可编辑 SVG 和简短图注。
```

**如果有特别想讲清楚的地方，可以接着往下写。** 下面三段是根据成稿补写的例子，分别适用于不同的论文。

**OpenVLA**

```text
同一张桌上放着茄子、红瓶和锅，夹爪的起始位置相同。分别让它把茄子或红瓶放进锅里。
请对照两条指令，挑出表示横向移动的动作词元，画清它对应哪个区间，夹爪因此往哪边移动。
```

**ACT**

```text
用双臂给遥控器装电池的例子。挑一个实际执行时刻，把前几次预测中对应这个时刻的右腕姿态对齐。
画出这些预测怎样加权得到当前的关节目标，再画左手扶住遥控器、右手压入电池的动作。
```

**SuperNav**

```text
机器人隔着玻璃看到了红沙发，直接朝它走却走不过去。请在画面上标出最初选的点和后来改选的门口。
把移动受阻后返回的信息接回下一次判断，再把新选的点连到执行器。这个绕行过程仅作示例。
```

<details>
<summary>这三张图当时实际用了什么 Prompt？</summary>

OpenVLA、ACT 和 SuperNav 分别在新会话里绘制。三次复测所用的 Skill 入口、两幅教学小样和绘图脚本都与 1.4.0 公开版一致。每个工作目录起初只有完整的 `embodied-figmaster/` 文件夹和去掉原图、图注的论文文字 `method.txt`。三个 Agent 收到的指令相同，任务示例和构图由它们各自选择。下面将路径换成了占位符，并分行显示。

```text
用 $embodied-figmaster 给 method.txt 里的论文绘制一张英文方法总图，交付完整图件。
你的独立工作目录是 {独立目录}，
只用该目录内的 embodied-figmaster/SKILL.md 及其随附资源和 method.txt。
请在此目录内工作和保存产物，
不访问其他项目、会话、外部论文、网络资料、历史图片或其他绘图 Skill，不委派。
可使用本机通用运行时和内置工具，工具为本次新生成的素材可读写。
完成后告知交付路径和实际未完成的检查。
```

1.4.0 已经把看小样、单独制作素材和检查成稿写进绘图流程。三次复测只提供了论文文字，场景和机器人姿态由 Agent 用图像工具另行制作。可用工具、字体和选取的案例都会影响成图。

</details>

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
