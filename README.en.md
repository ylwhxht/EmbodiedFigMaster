# FigMaster-Skill

## Why use FigMaster?

**Turn a method description into an editable draft for your next research discussion.** Why does one suppression rule miss the penguin behind its neighbor? [Follow the overlapping boxes](demo/nms-flow/selection.svg) to see which disappear and which change order. Edit each label, outline or arrow in the SVG. [More examples](docs/GALLERY.md)

For embodied AI papers, [`$embodied-figmaster`](embodied-figmaster/SKILL.md) connects what a robot observes to decisions such as taking a detour or retrying a grasp. [Install it independently](docs/INSTALL.md) or keep using `$method-figure` for general method diagrams.

## How we teach AI to draw

These ten instructions grew out of our figure revisions. You can copy this updated version into a prompt without installing the skill.

1. Read the title, abstract, introduction and method. Locate the original limitation and check each contribution’s inputs, effect and downstream consumer. Distinguish training from inference.
2. Let dependencies determine the layout. A long pipeline can use abbreviations above and matching details below. Enlarge a single change in place. Align comparisons and return feedback to the object it updates.
3. Study a reference for its density, type, palette, grouping, lines and placement of pictures next to words. Derive the branches, module count and spatial relationships from the current paper.
4. Pick a concrete case where the alternatives visibly diverge. Keep an object, word, patch or candidate recognizable across steps by its position, appearance or marking. Distinguish illustrations from measurements.
5. Give the key operation enough room. Show the target revealed when a robot moves, the positions connected after a window shifts or the detection outline that disappears. Redraw any middle step that requires a lookup between two pictures.
6. Show what enters each critical step, what triggers the change, what changes and who uses it. Put a short action label beside the change and conditions at the branch. Remove panels that contain only a heading, icon or conclusion.
7. Never make the reader reconstruct the mechanism from a table, rows of score bars, calculations or checkmarks. Verify numbers off the canvas. Put essential dimensions and thresholds beside their objects. Trace the causal path with scores, tables, equations and captions covered.
8. Use English by default and one main typeface throughout a figure. Try Arial for dense labels, Times New Roman for a traditional layout or a rounded hand for sparse illustrations. Use near-black text, a few accent headings, whitespace and light borders. Check the printed size, crossings, overlaps and labels.
9. Preserve approved structure, artwork and style. Locate the point where the reader loses the thread, edit that part and its affected connections, then check the same example for lost information.
10. Supply an editable source and a high-resolution preview. Keep text, equations, shapes, arrows, nodes and plots independently editable. Use replaceable transparent assets for complex scenes and robots. Change one label, move a node, save and reopen.

## Ablation comparison

Both columns use the same five method descriptions. On the left are previously published English figures from [CCF-A Skills](https://github.com/kay-kuo/CCF-A-Skills/tree/4fa8f334b194f96f5e3c54414d026c8a4172dbab/skills/ccf-figure-table). On the right are new figures drawn by independent agents with a [FigMaster 3.5 development build](method-figure/SKILL.md). Versions and revision passes differ. [Read both prompts and the revision notes](demo/ablation/comparison.md).

Select a paper name for the input, an image for the full view or SVG or JS for the source.

| **CCF-A Skills** | **FigMaster-Skill** |
| ---------------- | ---------------------- |
| [**NeRF**](demo/ablation/nerf/method.txt) · [SVG](demo/ablation/nerf/ccf-a.svg)<br>[![NeRF · CCF-A Skills](demo/ablation/nerf/ccf-a.png)](demo/ablation/nerf/ccf-a.png) | [**NeRF**](demo/ablation/nerf/method.txt) · [SVG](demo/ablation/nerf/figmaster-3.5.svg)<br>[![NeRF · FigMaster-Skill](demo/ablation/nerf/figmaster-3.5.png)](demo/ablation/nerf/figmaster-3.5.png) |
| [**Swin Transformer**](demo/ablation/swin/method.txt) · [SVG](demo/ablation/swin/ccf-a.svg)<br>[![Swin Transformer · CCF-A Skills](demo/ablation/swin/ccf-a.png)](demo/ablation/swin/ccf-a.png) | [**Swin Transformer**](demo/ablation/swin/method.txt) · [SVG](demo/ablation/swin/figmaster-3.5.svg)<br>[![Swin Transformer · FigMaster-Skill](demo/ablation/swin/figmaster-3.5.png)](demo/ablation/swin/figmaster-3.5.png) |
| [**MoCo**](demo/ablation/moco/method.txt) · [JS](demo/ablation/moco/ccf-a.cjs)<br>[![MoCo · CCF-A Skills](demo/ablation/moco/ccf-a.png)](demo/ablation/moco/ccf-a.png) | [**MoCo**](demo/ablation/moco/method.txt) · [SVG](demo/ablation/moco/figmaster-3.5.svg)<br>[![MoCo · FigMaster-Skill](demo/ablation/moco/figmaster-3.5.png)](demo/ablation/moco/figmaster-3.5.png) |
| [**RAG**](demo/ablation/rag/method.txt) · [SVG](demo/ablation/rag/ccf-a.svg)<br>[![RAG · CCF-A Skills](demo/ablation/rag/ccf-a.png)](demo/ablation/rag/ccf-a.png) | [**RAG**](demo/ablation/rag/method.txt) · [SVG](demo/ablation/rag/figmaster-3.5.svg)<br>[![RAG · FigMaster-Skill](demo/ablation/rag/figmaster-3.5.png)](demo/ablation/rag/figmaster-3.5.png) |
| [**MAE**](demo/ablation/mae/method.txt) · [SVG](demo/ablation/mae/ccf-a.svg)<br>[![MAE · CCF-A Skills](demo/ablation/mae/ccf-a.png)](demo/ablation/mae/ccf-a.png) | [**MAE**](demo/ablation/mae/method.txt) · [SVG](demo/ablation/mae/figmaster-3.5.svg)<br>[![MAE · FigMaster-Skill](demo/ablation/mae/figmaster-3.5.png)](demo/ablation/mae/figmaster-3.5.png) |
