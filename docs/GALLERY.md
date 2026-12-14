# 论文方法图的不同画法

[返回首页](../README.md) · [复核记录](../evaluation/README.md) · [绘图规则](../method-figure/SKILL.md)

[五组论文方法图 · 仅提供方法文字](../demo/text-only/README.md)

## 为什么后面那只企鹅会漏检？

![两框的重叠区域，硬抑制后消失的候选，以及衰减后换序的两个候选](../method-figure/references/plates/nms-flow.png)

选中 A 后，沿左下角的斜纹看两处重叠。D 几乎叠在 A 上，B 却还框住了旁边一只企鹅。上方的硬抑制将两框一起移除。下方的线性 Soft-NMS 让重叠更大的 D 失去资格，B 退到 C 后面，最后仍会入选。两张输出里的企鹅没有变化，留下的框不同。

[可编辑 SVG](../demo/nms-flow/selection.svg) · [五组方法图与提示词](../demo/ablation/comparison.md)

<details>
<summary>图外核算这组示意值</summary>

四个同类候选 A、B、D、C 的初始分数依次为 0.95、0.90、0.80、0.65。由图中轮廓求得 A 与 B、D、C 的交并比分别为 0.60、0.80、0。超过 0.50 才触发抑制，保留线为 0.20。硬抑制移除 B 和 D。线性衰减后 B 为 0.36，D 为 0.16，C 不变。先选择 C，它与 B 分离，B 随后入选。这个例子用于解释规则，不能推断实际检测精度。

</details>

## Swin-T 如何把局部操作放回整条主线？

![四个阶段沿上方排列，下方依次展开相邻图块合并、窗口注意力和移位窗口注意力](../method-figure/references/plates/swin-pipeline.png)

沿上方先看四个阶段的分辨率和通道数，再通过 (a)–(c) 找到需要细看的操作。下方的 A、B 固定在翠鸟身上，移位后才进入同一窗口。最右侧留给另一个问题，循环移位把本来相距很远的 P、Q 拼到了一起，如何阻止它们相互注意？

图中用 Arial 排密集的短名和尺寸。照片叠片指示空间位置，输出为示意。[Swin Transformer 第 3 节](https://arxiv.org/pdf/2103.14030#page=3) · [可编辑 SVG](../demo/layouts/swin-pipeline.svg)

## MAE 中，被遮住的第 11 块去了哪里？

![上方只有四块进入编码器，右侧补齐掩码并恢复顺序，下方逐块对照预测和目标](../method-figure/references/plates/mae-path.png)

同一幅帆船图有两条去路。可见的四块经过编码器，解码器补上掩码并按空间顺序还原位置。原图像素沿左侧直接送到下方，与预测结果并排。第 11 块没有进入编码器，却参与了重建损失。

图中用 4 × 4 网格说明数据流，重建画面为示意。[MAE 第 3 节](https://arxiv.org/pdf/2111.06377#page=3) · [可编辑 SVG](../demo/layouts/mae-path.svg)

## MoCo 中的两个视图来自同一张照片吗？

![星形标记出现在同一张图的两种增强里，另一张图的气球则有折线装饰](../method-figure/references/plates/moco-pair.png)

只看气球上的星星，就能认出裁剪和灰度翻转后的两个正样本视图。另一只气球与它同类，却来自另一张图。这张局部图只需几个词，采用 Comic Sans MS，只有 “Positive pair” 用深蓝色强调。[MoCo 第 3 节](https://arxiv.org/pdf/1911.05722#page=3) · [可编辑 SVG](../demo/layouts/moco-pair.svg)

## 表示学习、文本检索与体渲染

[MoCo](../demo/ablation/moco/figmaster-3.5.svg) 在正负样本相遇处画出鱼的两种视图。[RAG](../demo/ablation/rag/figmaster-3.5.svg) 让两段证据流向整个船名或其中的词。[NeRF](../demo/ablation/nerf/figmaster-3.5.svg) 用一条射线对齐粗采样与细采样。

<details>
<summary>早期改稿存档，含演算与多色排版</summary>

## 同样是热气球，为什么得分更高的那个是负例？

![沿星形标记找回原图，再追踪队列里保留和替换的键](../demo/earlier/moco-flow.png)

沿着红气球上的星形标记，可以找到同一张图的裁剪和灰度视图。另一只气球的示意分数更高，但来自另一张图。队列里存的是特征向量，缩略图用来标识来源。图中取四个旧键和一个新键，展示先比较再更新的顺序。分数为构造示例。技术依据见 [MoCo 第 3 节和算法 1](https://arxiv.org/pdf/1911.05722#page=3)。

[可编辑 SVG](../demo/moco-flow/overview.svg) · [此前使用同一组插画的算式版](../demo/ablation/moco/figmaster.png)

## 两段话如何共同支持一个答案？

![第一段给出颜色，第二段给出车型，整句与逐词两种打分共用相同的输入](../demo/earlier/rag-flow.png)

第一段只说明颜色，第二段只说明车的种类。以 “red car” 为候选，整句打分时两段各有一个弱项。逐词混合时，“red” 主要得到 A 的支持，“car” 主要得到 B 的支持。两段都参与每个位置的打分。图中概率仅演示计算顺序。参见 [RAG 第 2 节](https://arxiv.org/pdf/2005.11401#page=3) 和[可编辑 SVG](../demo/rag-flow/evidence.svg)。

## 带图片输入的流程示例 · 75% 遮挡，编码器看到了哪几块？

![MAE 的可见输入与遮挡目标](../demo/mae/figmaster.png)

[MAE 第 3 节](https://arxiv.org/pdf/2111.06377#page=3)用随机遮挡构造自监督任务。狐狸耳朵所在的 4 号块进入编码器，右侧眼睛所在的 8 号块参与损失。两处对照共用一张底图。[看直接生图与 Skill 绘图的区别](../demo/mae/README.md)

## 同一点，换一个视角

![机车和两个视角对应到同一三维点](../demo/earlier/nerf.png)

[NeRF](https://arxiv.org/pdf/2003.08934#page=4) 的位置分支与观察方向分支在何处汇合？本例用金属高光引出这个问题。场景由自建几何、材质和相机生成。粗细两次计算采用简化的示意采样数。[查看重建程序](../demo/nerf/README.md)

## 同一张照片，改变注意力范围

![翠鸟胸前和翼上的两个位置，从不同窗口进入相同窗口](../demo/earlier/swin.png)

[Swin Transformer](https://arxiv.org/pdf/2103.14030#page=3) 在特征层级上引入移动窗口。下方把第 3 阶段展开，保持位置 A、B 不动，读者可以直接比较两者能否互相注意。翠鸟是本项目生成的示例图，叠片展示空间索引，分类和检测输出仅为示意。

## 同类与同图有什么区别

![同一海鹦的两次增强、解耦的编码器更新和两行队列](../demo/earlier/moco.png)

[MoCo](https://arxiv.org/pdf/1911.05722#page=3) 案例的照片由本项目生成。两只鸟来自不同图像，灰色和蓝色海鹦却来自同一张。沿队列中的黄鸟向下读，可以看见批次变化时被保留的键。实际队列保存特征向量。

## 一组条件概率，两种汇总顺序

![熊猫案例从两条文字证据计算整句和逐词得分](../demo/earlier/rag.png)

[RAG](https://arxiv.org/pdf/2005.11401#page=3) 的熊猫版把两个文档的文字证据放在插图旁边。遮住动物后，仍可凭“是否属于熊类”和“是否食竹”区分答案。索引抽屉和动物是本项目生成的示意素材。

![行星案例从同一张表向右按行聚合，向下按列聚合](../demo/earlier/rag2.png)

同一篇方法的另一种画法。行星纹理由程序生成。模型只读文本，行星图帮助定位两个候选词。两幅图均使用自拟段落和示例概率，不代表真实检索结果或模型性能。

## 从可编辑的局部图开始

![带右移输入的自注意力与第三行概率](../demo/decoder-mask/decoder-mask.svg)

[Attention Is All You Need，第 3 节](https://arxiv.org/pdf/1706.03762#page=3) 解释了右移输入和未来位置遮罩。[打开 SVG](../demo/decoder-mask/decoder-mask.svg) 可检查每个词、掩码、概率和箭头。图中使用一组手算分数，不需要照片或模型。

</details>

## 来源与使用

这些图是 Method Figure contributors 为解释论文方法制作的独立示意，包含程序渲染或生成式工具制作的案例。未附原论文插图、训练集、外部字体或用户提供的未发表参考图。使用本项目示例时保留 [MIT 许可](../LICENSE)。讨论论文贡献时请引用对应的原论文。
