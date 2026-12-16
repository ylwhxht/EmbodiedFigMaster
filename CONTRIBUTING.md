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
node embodied-figmaster/scripts/svg-check.cjs docs/clearance.svg build/preview 178 7 2460
```

用生成的 `build/preview/clearance.png` 更新首页预览。新任务优先验证 Skill 能否在未见原图的情况下画清决策依据。只涉及文案时，可用未见过的场景试写标签，核对会改变分支的条件和阈值是否完整。

## 生成安装包

同步技能 metadata、两个插件清单和[更新记录](CHANGELOG.md)的版本号。将新增的公开文件登记在[打包清单](tools/release-files.txt)。核对每个文件的来源与内容后，在空目录构建。

```sh
python tools/release.py --out build/packages
```

`embodied-figmaster-<version>.zip` 只含可独立安装的技能，`EmbodiedFigMaster-<version>-source.zip` 包含公开源码。校验摘要见 `SHA256SUMS.txt`。CI 在 Ubuntu、Windows 运行检查，在 Ubuntu 上传构建产物。创建新标签或 GitHub Release 单独进行。
