# 安装、更新与本地工具

[返回首页](../README.md) · [开发与打包](../CONTRIBUTING.md)

下载并解压[当前源码](https://github.com/ylwhxht/FigMaster-Skill/archive/refs/heads/main.zip)后，在仓库根目录运行安装器。通用方法图默认使用 [`$method-figure`](../method-figure/SKILL.md)。画机器人感知、导航与操作决策图时，可单独安装 [`$embodied-figmaster`](../embodied-figmaster/SKILL.md)。[v3.1.0](https://github.com/ylwhxht/FigMaster-Skill/releases/tag/v3.1.0) 保留改名前的版本和包名。

## 安装 EmbodiedFigMaster

```sh
python tools/install.py --skill embodied-figmaster --dest "~/.agents/skills"
python tools/install.py --skill embodied-figmaster --dest "~/.agents/skills" --apply
```

首行预览，第二行安装。在新会话中输入 `$embodied-figmaster` 并附论文方法。升级时也要指定 `--skill embodied-figmaster`，备份文件以对应的技能名开头。用独立安装包时直接复制整个 `embodied-figmaster` 文件夹。切分素材时需要 `sharp`，导出论文 PDF 时需要 `pdf-lib`，详见[制作与验收](../embodied-figmaster/references/production.md)。

## 选择一个安装位置

[Codex 技能文档](https://developers.openai.com/codex/skills/) 与 [Claude Code 技能文档](https://code.claude.com/docs/en/skills)列出了不同作用域的技能目录。

| 作用域 | 传给 `--dest` 的父目录 |
|---|---|
| Codex 当前用户 | `~/.agents/skills` |
| Codex 指定项目 | 目标项目的 `.agents/skills` 绝对路径 |
| Claude Code 当前用户 | `~/.claude/skills` |
| Claude Code 指定项目 | 目标项目的 `.claude/skills` 绝对路径 |

如果现有客户端已经从另一个路径发现了同名技能，请使用那个技能父目录原地升级，避免加载两份同名技能。不要把技能名重复加到参数中。

## 安装通用版 method-figure

**技能单包**　解压后，把唯一的 `method-figure` 文件夹整个复制到上表选定的位置。确认最终路径是 `技能父目录/method-figure/SKILL.md`，并且 `references`、`agents`、`scripts` 仍相邻。已有自定义版本时先备份，或使用下面的升级命令。

**完整仓库**　以下命令均从仓库根运行。Windows 可将 `python` 换成 `py -3`，macOS 或 Linux 可用 `python3`。安装器要求 Python 3.10+。

```sh
python tools/install.py --dest "~/.agents/skills"
python tools/install.py --dest "~/.agents/skills" --apply
```

在新会话中输入 `$method-figure`，或在支持技能列表的客户端检查名称。Claude Code 可用 `/method-figure` 调用直接安装的技能。仓库还提供 [Codex 插件清单](../.codex-plugin/plugin.json) 与 [Claude Code 插件清单](../.claude-plugin/plugin.json)，供对应加载器使用。直接复制技能无需先安装插件。仓库不附在线市场地址。

## 更新与恢复

```sh
python tools/install.py --dest "~/.agents/skills" --upgrade
python tools/install.py --dest "~/.agents/skills" --upgrade --apply
```

文件相同不会重复写入。文件不同时，第二条命令会将整个旧目录保存为同级的 `method-figure-backup-*.zip`，再切换到新版本。更新会替换未随新版本分发的本地附加文件，请从备份中按需取回。若要恢复，先把当前技能移到扫描路径外，核对备份内容后将 ZIP 解压到原技能父目录。卸载时将技能目录移出扫描路径即可。备份中可能含个人素材，请保存在本地。

工具拒绝目录联接、符号链接、嵌套技能、文件系统根目录和含 `..` 的路径。使用实际的绝对路径或手动复制。工具不自动下载依赖、不启动服务、不写入客户端配置。

## 按需安装依赖

| 操作 | 环境 |
|---|---|
| 阅读技能、浏览已有 PNG | 支持技能的客户端或图片查看器 |
| 本地安装与图层检查 | Python 3.10+。核对解码像素和测量文字时另装 Pillow |
| 生成离线编辑器 | Node.js，建议 22.15+。生成的 HTML 只需要浏览器 |
| 渲染与版面检查 | Node.js 22.15+、Playwright、Chromium 或本机 Chrome |
| 重建三维样例 | Python 3.10+、Pillow、Node.js 22.15+ |
| 按论文独立生图 | 由运行技能的客户端提供图像能力，或按题材用建模和矢量演示 |

在专用的仓库副本中可这样安装预览依赖。若 Node 所在目录已有 Playwright，可直接使用。脚本会查找本地 Chromium 与常见的 Chrome、Edge 路径，也可用 `CHROME_PATH` 传入可执行文件的完整路径。

```sh
python -m pip install Pillow
npm install --ignore-scripts --no-save --no-package-lock playwright@1.62.1
npx playwright install chromium
node method-figure/scripts/svg-check.cjs demo/decoder-mask/decoder-mask.svg build/preview 178 7 4205
```

最后一行生成约 600 ppi、178 mm 宽的 PNG 和检查报告。目标刊物有具体规定时替换宽度和字号阈值。字号估算不单列上下标，仍要检查印刷预览。使用新素材的图稿另见[来源核对](../method-figure/references/svg-check.md)。

## 字体与编辑

默认英文标签使用 Comic Sans MS，数学符号使用 Cambria Math。没有这些字体时，可安装有使用权限的替代字体，再同时配置绘图和渲染环境。`PEN_FAMILY` 与 `PEN_MATH_FAMILY` 指定浏览器字体族，`PEN_REGULAR`、`PEN_BOLD`、`PEN_MATH` 指向测宽所用字体文件。已导出的 SVG 只引用字体名称。换机器后如有回退，请与原 PNG 比较，按需在 SVG 内调整间距。

用 `editor.cjs` 生成的 HTML 嵌入了所选图稿，可离线运行。只加载可信的自包含静态 SVG。若图稿包含未发表内容，编辑器文件也包含这些内容。
