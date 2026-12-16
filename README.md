# EmbodiedFigMaster

[English](README.en.md) · [安装](docs/INSTALL.md) · [Skill 原文](embodied-figmaster/SKILL.md) · [绘图原则](embodied-figmaster/references/principles.md)

**给一段具身智能论文的方法正文，画出机器人看见了什么、为什么这样行动、行动后又改变了什么。**

比如，送货机器人明明离左侧通道更近，为什么绕到右边？把包裹和通道画在同一尺度上，斜纹就能标出会撞上货架的部分。读者沿着图看一遍，便能理解载荷怎样改变路线选择。

[![机器人载货后无法通过较窄的 A 通道，改走 B 通道](docs/clearance.png)](docs/clearance.svg)

[可编辑 SVG](docs/clearance.svg) · [示例源码](embodied-figmaster/scripts/illustrated.py) · [复现与导出](docs/INSTALL.md#复现示例)

## 我们的优点

- **先拿到能讨论的图稿。** 从题目、摘要、引言和方法中提炼关键决策。常规流程用短名带过，重点展开机器人在哪一步改变了判断。
- **把证据放到动作旁边。** 导航画出视线和遮挡，抓取画出接触和滑脱，空间记忆画出旧记录如何被观测纠正。读者可以先读主线，再看局部。
- **保留下一轮修改的余地。** 交付高清 PNG、矢量 PDF 和分组 SVG。文字、箭头、节点与技术标注可单独编辑，复杂场景和机器人是可替换的独立素材。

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

## 我们怎么教 AI 画图

下面的原则来自具身智能论文的实际改稿。没装 Skill 也可以直接复制。

1. 读懂原方法在哪种情形下失效，找出创新插入的位置、输入、输出和后续使用者。明确区分训练与执行、预测与实测。
2. 选一个能看出差异的任务。让读者沿着场景变化、判断依据和后续动作追踪因果关系。
3. 按方法本身的依赖组织画面。主线紧凑时可在下方展开关键模块，多分支按实际交互连接，闭环标清回写位置。
4. 支持分层阅读。主标题和箭头能概括流程，单独看核心局部也能理解操作。组内紧凑，组间留出空间。
5. 把细节留给创新。具体画出哪里被挡住、什么位置发生偏差、哪条记忆被修正。常规组件保留名称和必要接口。
6. 在决策发生处展示输入、依据、操作和后果。遮住分数、公式和长说明，关键变化仍应看得懂。
7. 按用途分别制作取景、透明物件和角色动作。只制作画面需要的视角，统一光线、材质和姿态。定量关系和实验结论须有可核验的依据。
8. 英文短句写清动作和对象。分支标条件，回线标新证据，出口写实际状态。避免靠报数或并列词凑标题，保留改变判断的数值与单位。
9. 同图统一主字体，正文以近黑为主。用少量颜色、明暗、形状和留白区分主次。范图只借鉴视觉品质和组织方式。
10. 检查缩略图、灰度图和实际印刷尺寸，试改文字和节点后重新打开源文件。改稿时保留认可的结构和素材，只调整有问题的区域。

## 场景和机器人怎么做

<p align="center">
  <img src="embodied-figmaster/references/both.jpg" height="136" alt="室内取景，蓝色扶手椅与落地灯">
  <img src="embodied-figmaster/references/chair.png" height="126" alt="单独提取的目标椅">
  <img src="embodied-figmaster/references/explore.png" height="135" alt="机器人查看地图并寻找目标">
  <img src="embodied-figmaster/references/move.png" height="135" alt="机器人指向前进方向">
</p>

先选能看清物体关系的取景，再以它为参照制作独立物件和动作。把路径、框选和文字放回矢量层。上面是素材质量示意，新论文按任务另做素材。[制作与返修](embodied-figmaster/references/art-direction.md) · [素材提示词](embodied-figmaster/references/asset-prompts.md) · [构图拆解](embodied-figmaster/references/plates.md)

[MIT](LICENSE) · [参与维护](CONTRIBUTING.md) · [版本记录](CHANGELOG.md)
