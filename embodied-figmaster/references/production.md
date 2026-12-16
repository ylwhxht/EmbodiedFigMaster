# 从素材到可编辑成稿

## 使用方式

> 请用 $embodied-figmaster 为以下具身智能方法画一张英文论文系统图。选择能揭示局限的案例，让读者看见创新怎样改变判断。按需制作独立高质量素材，矢量排图。交付可编辑 SVG、PDF、高清 PNG 和图注。

## 先做局部

1. 记录论文依据、读者问题、任务案例、最重要的差异与上下游。固定尺寸、保留区和反馈通道。新图默认 2048 × 1152。印刷宽度用实际版心乘排版比例。若未提供，先按 178 mm 估算并注明。用户指定的其他尺寸或已认可的改稿优先。
2. 复杂素材按[取景和动作](art-direction.md)制作。先查看最关键的两帧和动作在实际大小下是否足以解释判断。技术示意可以由匹配的分镜组成。精确测量和数据图只用可验证材料。保留原片与生成条件，分别保存透明物件和取景。
3. 用矢量工具组装。普通内容先靠距离和对齐分组。框仅在范围不清或需要强调时出现。按技术归属为取景、标记、动作、关系边和反馈线分组。图片不能烘焙图内标签。文字、公式、算子、箭头、节点与数据图可分别修改，复杂素材可以独立替换。箭头要有实际接收点。
4. 导出并打开成品。先修技术误读，再修主次、素材与局部排版。保留获认可的版本，记录第一处误读与修复，修改后重查相关箭头、裁切和标记。

## 配套实现

可使用其他矢量工具。以下命令在技能根目录执行，项目另存。Python 3.10+，Pillow 可选，用于按字体测宽和解码素材。Node.js 22.15+，预检用 playwright 和 Chromium，印刷导出加 pdf-lib，分片用 sharp。模块可安装在项目目录并从项目通过绝对脚本路径调用，或配置 NODE_PATH。浏览器可用 CHROME_PATH 指定。依赖缺失时使用当前环境已有的合适工具，避免覆盖原始文件。

```sh
node scripts/sheets.cjs project/cuts.json project/art
python scripts/check_sources.py project/frame.svg --new-dir project/art --out project/trace.json
python scripts/inspect_layers.py project/frame.svg
node scripts/svg-check.cjs project/frame.svg project/print 178 7 4205 --paper
node scripts/editor.cjs project/editor.html project/frame.svg
```

第一行仅用于分镜素材，清单见素材指南。第二、三行检查自包含性与图层。新项目位图在 inspect_layers 中可能显示未登记，需用 check_sources 对照本次真实文件。第四行参数分别为印刷宽度 mm、字号警戒 pt 和 PNG 像素宽度。按 600 ppi 导出时像素宽约为 mm × 600 ÷ 25.4。去掉 `--paper` 仅导出 PNG 和常规检查。最后一行可打包离线编辑器。

用 Python 组装时将技能 scripts 目录加入 sys.path。从 `illustrated` 导入 `Diagram`。使用 `Diagram(2048,1152,'Title',178,font='Comic Sans MS')`，或按信息量选 Arial、Comic Neue、Times New Roman。PEN_REGULAR 与 PEN_BOLD 可指向实际字体文件。文字超过可用区域时先缩短标签。示例片段如下。

```python
with f.group('candidate-a'):
    f.img('project/art/blocked.png', 80, 320, 480, 300, 12, '#9f510f', 'camera-a')
    f.stage('tag-a', 121, 361, 'A', 'amber', 26)
    f.t(320, 664, 'Leaves block the view', 35)
```

`img` 圆角参数为 0 时等比完整放入，正值时居中填满相框并裁切。真实精确像素标注须核对裁切。图在 `f.save('project/frame.svg')` 后再执行预检。

## 确认标签与图意一致

对照原文读一遍分支和反馈。若标签仍靠读者猜动作、对象或判断依据，按[图内短句](grammar.md)改写，必要时删去重复说明。用 svg-check.cjs 时，查看 `.qa.json` 的 `reviewWording`，逐项确认数量是否影响决策、并列词是否交代了具体关系。提示仅用于定位英文句式，允许必要的技术用语。脚本不会改写文字，也不能判定图意。没有提示也要核对图文，改完重新检查排版。

## 五轮目视复核

- **缩读** 打开 `.quarter.png`（设计宽度的 25%）。读者能先找到贡献，顺着主标题与箭头说明任务、改变及后果。核对报告中 wide16by9，非默认比例应有实际依据。
- **局部与归属** 单看每个核心局部，输入、证据、动作、结果都能定位。遮掉底框后，靠距离仍能分辨归属。沿出口反查来源，尤其检查互斥出口、训练支路、并行条件和回写时刻。
- **遮挡测试** 用 `with f.group('loss', role='formula'):` 标公式。可用 score、table、calculation、explanation 分别标分数、表格、演算和长说明。标记后查看 `.flow.png`。把大幅上下文图标为 context，查看 `.detail.png`。只有确实改变画面才生成对应预览。无标记时手动遮住。若只剩开头和结尾，回去补最关键的中间变化。
- **视觉质量** 将范图和成稿按同等内容宽度并排看，再看 `.gray.png`。比较材质、自然光、角色姿态、轮廓、字重、主次与空间利用。素材被黑框围死、角色重复站立或背景全部同灰时局部修正。
- **印刷与编辑** 打开 PDF 检查单页宽高、关键线条、文字可选、图像清晰与字形缺失。核对 `.qa.json` 的字号、越界、重叠、箭头和 ID。警戒值不等于人工通过。改一个短句、移动节点、另存并重开 SVG。不能保持独立编辑时说明限制，不把合成位图包装成可编辑源文件。

默认提供 PNG、PDF、分组 SVG 和图注。项目需要时带上独立素材、提示词和重建脚本。图注明确哪些是合成示意、哪些能支撑定量结论。
