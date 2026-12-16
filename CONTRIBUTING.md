# 维护与发布

欢迎附带可复现问题、最小案例与预期读图结果。请勿提交未发表的论文、私人会话、登录信息、字体文件或没有分发许可的图片。

## 目录约定

- `method-figure/` 与 `embodied-figmaster/` 可分别安装。运行时引用只指向各自目录内的文件。视觉参考仅用于设计与质量校准。
- `demo/` 提供可运行源码与可直接编辑的样例。`docs/` 和 `evaluation/` 供读者及维护者使用。
- `tools/` 提供本地安装、检查与打包。`tests/` 放行为测试。把临时图、截图和本地编辑器放到 `build/`。

## 本地验证

仓库根目录使用 Python 3.10+ 和 Node.js 22.15+。安装器本身只需标准库。以下命令在专用开发环境中运行。

```sh
python -m pip install -r requirements-dev.txt
python tools/validate.py
python -B -m unittest discover -s tests -v
npm install --ignore-scripts --no-save --no-package-lock playwright@1.62.1
npx playwright install chromium
python tools/check_demo.py
```

最后一条命令在 `build/nerf` 不存在时生成示例，核对投影、合成颜色和位图来源。它还渲染各示例，检查两次遮挡能否分别隐藏两端场景或辅助定量层，以及浏览器中的修改、另存、撤销和重开。若要验证建模源变更，可在空白副本中复测。检查器会使用本机已安装的浏览器，编辑器自动化默认使用 Playwright Chromium，也可设置 `CHROME_PATH`。另按[复核记录](evaluation/README.md)目视检查关键变化。历史图放在 `demo/earlier/` 和历次对照中。

## 生成发布包

更新版本时同步对应技能的 metadata 与 [CHANGELOG.md](CHANGELOG.md)。两个插件清单的版本沿用 `method-figure`，`embodied-figmaster` 独立编号。增加公开文件时，在 [发布文件清单](tools/release-files.txt) 中登记相对路径，再查阅每个新文件的来源和内容。该清单只允许公开源码和项目示例。技能目录中的未登记文件会导致校验失败。

```sh
python tools/release.py
```

默认输出到空目录 `dist/`，也可传入 `--out build/packages`。发布器只打包清单里的文件，统一文本换行、成员顺序和时间戳。每个技能按各自的版本号生成独立 ZIP，完整仓库另打包，`SHA256SUMS.txt` 记录压缩包摘要。请在同一工具环境中复核可重复构建。不同的压缩库版本可能改变压缩包字节。

发布前在空目录解压，重新运行安装预览、正式安装、重复安装与示例检查。对照版本和摘要，检查 Git 状态。通过后可在目标仓库创建同版本的标签并附上安装包、源码包和摘要。持续集成仅生成构建产物，不会代为发布或写入远端仓库。

## 兼容性

[Agent Skills 规范](https://agentskills.io/specification)定义技能入口。[Codex 插件文档](https://developers.openai.com/codex/plugins/build)和 [Claude Code 插件文档](https://code.claude.com/docs/en/plugins-reference)说明各自的清单。清单校验只能核对本地元数据与路径。若计划通过某个客户端的插件市场上架，还需在该客户端实际验证发现、安装和运行。
