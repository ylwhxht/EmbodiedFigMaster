# Method Figure

Turn an academic paper, a method description or a rough sketch into an editable scientific illustration. Follow a concrete example through the change in the architecture and its downstream effect.

[简体中文](README.md) · [Gallery](docs/GALLERY.md) · [Evaluation](evaluation/README.md) · [MIT](LICENSE)

![A kingfisher image illustrates patch merging, two shifted window layouts and the wraparound mask in Swin Transformer.](method-figure/references/plates/swin.png)

The two marked positions stay fixed as the window boundary moves. The zoom connects the change in attention to the stage where it happens. The image is an illustrative input. No model predictions are shown.

## Install

From the repository root, use Python 3.10 or later. Preview the destination before applying the copy. The installer uses the standard library.

```sh
python tools/install.py --dest "~/.agents/skills"
python tools/install.py --dest "~/.agents/skills" --apply
```

For Claude Code use `~/.claude/skills` as the parent directory. Alternatively, copy the standalone `method-figure/` directory into the skill root supported by your client. Keep only one active copy. To update an existing different installation, add `--upgrade` to the preview and apply commands. The installer stores the previous folder in a ZIP beside the installation before replacing it. To restore it, move the current folder aside and extract that ZIP into its parent.

Start a new session and attach the paper or method text.

> Use $method-figure to draw an editable overview of this paper. Choose a single example that makes the new mechanism visible. Check it at a print width of 178 mm. Return SVG, PNG and a short caption.

The skill instructions and local editor interface are in Chinese. Specify the language of your labels in the request. The five included examples have English labels. Additional languages depend on the fonts available to your renderer.

## Try the tools

With Node.js 22.15+ you can open a working example in a local editor. Run the following command, then open `build/edit.html` and save a copy of the SVG after editing.

```sh
node method-figure/scripts/editor.cjs build/edit.html demo/decoder-mask/decoder-mask.svg
```

Rebuild a complete illustration from geometry with Python, Pillow and Node.js. No pretrained model, npm module or image service is needed for this demo.

```sh
python -m pip install Pillow
python demo/nerf/build.py
python demo/nerf/verify.py build/nerf
```

[The NeRF example](demo/nerf/README.md) renders four cameras and checks projections, sample sets and weighted colors. Choose a fresh destination using `--out` for a second run. Browser previews use Playwright and Chromium. Font files are not bundled. Equations are editable SVG text and shapes. Detailed images are replaceable raster layers.

## Project layout

- [Skill and runtime resources](method-figure/SKILL.md)
- [Editable causal masking example](demo/decoder-mask/decoder-mask.svg)
- [Setup, browser dependencies and print sizes](docs/INSTALL.md)
- [Tests and release builds](CONTRIBUTING.md)

The project layout draws inspiration from [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills). This standalone skill has no dependency on that collection. All teaching examples are synthetic. They do not report experimental performance.

Copyright © 2026 Method Figure contributors · [MIT License](LICENSE)
