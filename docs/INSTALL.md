# 安装 EmbodiedFigMaster

[返回首页](../README.md) · [技能入口](../embodied-figmaster/SKILL.md) · [维护与打包](../CONTRIBUTING.md)

下载[当前源码](https://github.com/ylwhxht/EmbodiedFigMaster/archive/refs/heads/main.zip)并解压。也可以使用 Git。

```sh
git clone https://github.com/ylwhxht/EmbodiedFigMaster.git
cd EmbodiedFigMaster
```

## 安装和调用

将 `embodied-figmaster` 文件夹整体复制到技能父目录，或在仓库根目录用 Python 3.10+ 安装。安装器只使用标准库。以下命令依次预览、安装和确认文件一致。

```sh
python tools/install.py --dest "~/.agents/skills"
python tools/install.py --dest "~/.agents/skills" --apply
python tools/install.py --dest "~/.agents/skills"
```

按客户端实际配置调整 `--dest`。Codex 可使用 `~/.agents/skills`，Claude Code 可使用 `~/.claude/skills`。项目内安装可用项目的 `.agents/skills` 或 `.claude/skills` 绝对路径。父目录参数无需追加技能名。最终应能找到 `embodied-figmaster/SKILL.md` 和相邻的 `agents`、`references`、`scripts`。

打开新会话，调用 `$embodied-figmaster`，附论文正文和任务要求。通过 Claude Code 直接安装时使用 `/embodied-figmaster`。仓库还包含 [Codex 清单](../.codex-plugin/plugin.json) 和 [Claude Code 清单](../.claude-plugin/plugin.json)。无需同时安装多个副本。

## 更新与恢复

```sh
python tools/install.py --dest "~/.agents/skills" --upgrade
python tools/install.py --dest "~/.agents/skills" --upgrade --apply
```

安装器只更新选定父目录下的 `embodied-figmaster`。相同文件跳过写入，有差异时先将原目录存为同级 `embodied-figmaster-backup-*.zip`。备份可能含个人素材，留在本地。恢复时先将现有目录移出扫描路径，再将备份解压到技能父目录。以前安装的其他技能不受影响。

旧仓库的本地克隆可运行 `git remote set-url origin https://github.com/ylwhxht/EmbodiedFigMaster.git` 更新远端。

## 复现示例

在仓库根目录运行。Python 负责生成 SVG，预览与 PDF 导出使用 Node.js 22.15+、Playwright、Chromium 和 pdf-lib。已有浏览器时可用 `CHROME_PATH` 指向可执行文件。处理外部图片时可选装 Pillow，切分素材时另需 sharp。

```sh
python embodied-figmaster/scripts/illustrated.py build/clearance.svg
npm install --ignore-scripts --no-save --no-package-lock playwright@1.62.1 pdf-lib@1.17.1
npx playwright install chromium
node embodied-figmaster/scripts/svg-check.cjs build/clearance.svg build/print 178 7 4205 --paper
node embodied-figmaster/scripts/editor.cjs build/editor.html build/clearance.svg
```

打开 `build/editor.html` 可离线修改、撤销和另存。预检参数依次为印刷宽度（毫米）、字号警戒值（磅）和 PNG 像素宽度。这里沿用横向局部示例的比例，完整新图默认 16∶9。按版心修改尺寸。脚本在 `build/print` 输出 PNG、PDF、灰度图、缩图和检查报告，逐项复核 `reviewWording`、文字重叠与越界。

图稿引用字体名称，未附字体文件。更换设备后请检查字体替代。可用 `PEN_FAMILY`、`PEN_REGULAR`、`PEN_BOLD` 指定字体族与测宽字体，`EMBODIED_FIGMASTER_ASSETS` 指向本项目独立素材目录。详见[制作与验收](../embodied-figmaster/references/production.md)。
