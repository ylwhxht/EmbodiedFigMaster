# FigMaster-Skill

**Fourteen rounds of revisions on one set of research figures. Ten rules we kept.**

[中文原文](README.md) · [The original instructions](method-figure/references/principles.md) · [Five pairs](#five-pairs-of-method-figures) · [MIT](LICENSE)

A robot was looking for a sofa with a red cushion facing the window. It could see the sofa and the cushion. Could it stop?

Our first diagram showed a beautiful room. Another version laid out the update equations in three columns. Neither showed what the robot still needed to find out.

We kept the full scene graph and opened up one sofa node. We put two observations of that same node side by side. Only one line changed. The second view showed the sofa and window together, so the robot could finally check the orientation. That single change explained the detour.

## Ten instructions you can use without installing anything

1. Read the title, abstract, introduction and method. Check the purpose, inputs, outputs and dependencies of each contribution.
2. Let those dependencies determine the layout. Choose the number of layers and columns yourself.
3. Borrow density, typography, colors, nesting, linework and the way an illustration meets its label from the reference.
4. Avoid one generic picture per large box. A page full of arrows, equations and check marks can obscure the mechanism just as easily.
5. Show the actual change where it happens. A camera angle, an action, a close-up or a score reversal can explain a difficult step.
6. Give each important region a concrete input, operation, condition and observable result where appropriate.
7. Show where a new operation enters the existing architecture, what problem it addresses and what changes downstream.
8. Check type size, intersections, overlap and agreement with the paper at the intended print width.
9. Keep the parts of the previous revision that already work. Fix the specific misunderstanding.
10. Deliver editable text, equations, containers, arrows, nodes and charts. Keep complex objects and characters on separate transparent layers.

## Five pairs of method figures

Each pair started with identical method text in two fresh sessions. Both artists worked without images, paper links or a prescribed style. The right side also had FigMaster-Skill 3.2.0 with its sample images and example index removed.

Click the paper name for the input text or a figure for the full image.

| Method text | Without skill | With FigMaster-Skill |
|---|---|---|
| [NeRF](demo/text-only/nerf/method.txt) | [![NeRF · Without skill](demo/text-only/nerf/without-skill.png)](demo/text-only/nerf/without-skill.png) | [![NeRF · With FigMaster-Skill](demo/text-only/nerf/with-skill.png)](demo/text-only/nerf/with-skill.png) |
| [Swin Transformer](demo/text-only/swin/method.txt) | [![Swin Transformer · Without skill](demo/text-only/swin/without-skill.png)](demo/text-only/swin/without-skill.png) | [![Swin Transformer · With FigMaster-Skill](demo/text-only/swin/with-skill.png)](demo/text-only/swin/with-skill.png) |
| [MoCo](demo/text-only/moco/method.txt) | [![MoCo · Without skill](demo/text-only/moco/without-skill.png)](demo/text-only/moco/without-skill.png) | [![MoCo · With FigMaster-Skill](demo/text-only/moco/with-skill.png)](demo/text-only/moco/with-skill.png) |
| [RAG](demo/text-only/rag/method.txt) | [![RAG · Without skill](demo/text-only/rag/without-skill.png)](demo/text-only/rag/without-skill.png) | [![RAG · With FigMaster-Skill](demo/text-only/rag/with-skill.png)](demo/text-only/rag/with-skill.png) |
| [MAE](demo/text-only/mae/method.txt) | [![MAE · Without skill](demo/text-only/mae/without-skill.png)](demo/text-only/mae/without-skill.png) | [![MAE · With FigMaster-Skill](demo/text-only/mae/with-skill.png)](demo/text-only/mae/with-skill.png) |

[Ten editable SVGs](demo/text-only/README.md) · [Workflow with a supplied image · MAE fox](demo/mae/README.md) · [More examples](docs/GALLERY.md)

## Install

[Download the current source](https://github.com/ylwhxht/FigMaster-Skill/archive/refs/heads/main.zip). Copy `method-figure/` into `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. The installed skill retains its original name. Alternatively, from the repository root, preview and apply an installation with Python 3.10 or later.

```sh
python tools/install.py --dest "~/.agents/skills"
python tools/install.py --dest "~/.agents/skills" --apply
```

For an existing different installation, add `--upgrade` to both commands. Applying an upgrade backs up the previous directory as a ZIP beside the installation.

> Use $method-figure to draw this paper’s method. Follow one example through the step that changes the decision. Check it at 178 mm, then give me an editable SVG and PNG.

For a revision, name the version to keep, the question readers still cannot answer, and what the corrected figure should let them verify. Request native PowerPoint objects only when needed. The included local editor works with SVG. No PPTX converter is bundled.

[Installation details](docs/INSTALL.md) · [Validation](evaluation/README.md) · [Rebuilding the NeRF example](demo/nerf/README.md) · [Contributing](CONTRIBUTING.md)

The drawing instructions come from the team's own figure revisions. The repository layout takes inspiration from [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills).
