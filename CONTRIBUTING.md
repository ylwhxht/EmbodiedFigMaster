# 维护 EmbodiedFigMaster

仓库只维护 [embodied-figmaster](embodied-figmaster/SKILL.md)。图稿反馈请说明任务、哪一处证据被误读，以及预期的机器人行为。请用可公开的最小例子，勿提交未发表的论文、私人会话、登录信息、个人范图或未获分发许可的素材。

## 修改与验证

- `embodied-figmaster/` 包含独立运行所需的规则、参考和工具。所有本地引用都留在这个目录内。范图用于校准视觉质量。
- `docs/` 存放安装说明和公开的通道净宽示例。示例的可编辑源文件由 `scripts/illustrated.py` 生成，画面更新时在仓库根目录用下方命令同步。
- `tests/` 验证安装、恢复、来源追踪、编辑图层和可重复打包。`tools/check_demo.py` 验证载荷几何与选路、措辞提示、遮挡、字体、PDF 和离线编辑器。临时文件放在 `build/`。

在 Python 3.10+、Node.js 22.15+ 环境中运行。

```sh
python -m pip install -r requirements-dev.txt
npm install --ignore-scripts --no-save --no-package-lock playwright@1.62.1 pdf-lib@1.17.1
npx playwright install chromium
python tools/validate.py
python -B -m unittest discover -s tests -v
python tools/check_demo.py
```

只在更新首页示例时运行以下命令。检查 PNG 与 SVG 的箭头、字形和斜纹位置。图中 A 的有效通道小于载荷宽度，B 的通道应有余量。

```sh
python embodied-figmaster/scripts/illustrated.py docs/clearance.svg
node embodied-figmaster/scripts/svg-check.cjs docs/clearance.svg build/preview 178 7 2460 --embodied
```

用生成的 `build/preview/clearance.png` 更新首页预览。图件级改动用独立上下文做完整出图测试。仅做文案检查时请明确测试范围。

## 独立出图验证

从公开安装包解压到空目录，只放入去掉图、图注、版式描述的论文文字。新会话不继承改图记录，不提供已知失败、样图路径、材料库或定向构图提示。请求只写“用 $embodied-figmaster 给这篇论文绘制一张英文方法总图，交付完整图件”。保留输入与安装包摘要、实际提示、首次交付物及其渲染结果。不得把先前成图或其他会话的中间产物当作素材。

复核时另找未见论文与提示的读者试读主线、决定性局部与返回路径，再由了解论文的人检查技术准确性。复核时打开 SVG 另存重开，核对 PNG、PDF、遮字图、预检报告和素材来源。若需要修正，修改通用规则后换新上下文重测，定向人工改图另记。测试记录和正文不随安装包发布。

检查视觉迁移时，选用机制不同的论文，至少有一篇与打磨规则时用的任务不同。绘图方看不到验收范图。出图后才把范图和未修改的交付稿等宽显示，分别检查全图与各个核心局部。观察读者能否找到各组的入口、具体操作与后果，能否说出不同区域采用不同画法的原因。保留所有试次。反复出现相同任务条、相同分栏、互换后仍然成立的操作示意或过大的普通网络流程时，回到技能的设计步骤修改。不要把对某一篇论文的定向指令加进下一次出图请求。

公开包中包含两张独立教学小样。它们用于比较画风和局部结构，不能作为待交付图件的素材。实测时要确认解压后的独立技能能打开小样与正文内链接。用户范图、论文图片、旧设计、个人路径与本地会话只保留在本地。

## 生成安装包

同步技能 metadata、两个插件清单和[更新记录](CHANGELOG.md)的版本号。将新增的公开文件登记在[打包清单](tools/release-files.txt)。核对每个文件的来源与内容后，在空目录构建。

```sh
python tools/release.py --out build/packages
```

`embodied-figmaster-<version>.zip` 只含可独立安装的技能，`EmbodiedFigMaster-<version>-source.zip` 包含公开源码。校验摘要见 `SHA256SUMS.txt`。CI 在 Ubuntu、Windows 运行检查，在 Ubuntu 上传构建产物。创建新标签或 GitHub Release 单独进行。
