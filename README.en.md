# EmbodiedFigMaster

[中文](README.md) · [Installation](docs/INSTALL.md) · [Skill](embodied-figmaster/SKILL.md) · [Drawing principles](#how-we-teach-ai-to-draw)

**Turn an embodied AI method into an editable figure that shows what a robot observed, why it acted and what changed next.**

Route A is shorter. Why does the delivery robot take route B after picking up the parcel?

[![The parcel blocks passage A but fits through B](docs/clearance.png)](docs/clearance.svg)

[Editable SVG](docs/clearance.svg) · [Drawing code](embodied-figmaster/scripts/illustrated.py)

## How we teach AI to draw

These twelve principles grew out of actual figure revisions. You can copy them into a prompt even without installing the skill.

**Design priorities**　Technical accuracy › clarity of the contribution › layout and page fit › artwork and visual hierarchy › secondary details

1. **Identify the change.** Read the title, abstract, introduction and method. Locate the original limitation, where the new component intervenes, what it changes and which step uses its output. Distinguish training from inference and current reads from later updates. Omit unsupported details.
2. **Design for two reading depths.** Use module names to orient readers and put a short verb–object phrase beside each name to explain its function. Connect the main steps with brief labels. Expand the harder steps in place or below the main path. Carry a concrete example through the relevant modules so readers can track how the same object changes.
3. **Let the method determine the layout.** Start with a 16∶9 landscape canvas unless a publication format or approved draft calls for another size. Choose a close-up, parallel comparison, branching path, sequence or feedback loop to fit the dependencies. Study references for visual emphasis, density, artwork and labeling. Choose the columns and module count afresh.
4. **Group by proximity.** Align related parts, use common baselines and leave room between groups for connections. Add a light background or outline where it clarifies ownership. Use nested frames only when the inner operation belongs to the enclosing one.
5. **Give the contribution visual priority.** Compress routine operations into familiar shapes and short names. Reserve space for the comparisons that require reasoning. Equal widths help direct comparisons, but routine steps need less visual emphasis.
6. **Show a complete decision where the innovation occurs.** Draw the input state, evidence, operation, change and downstream consequence. Compare the same object under different conditions to explain occlusion, filtering, aggregation or reordering. A highlighted winner alone leaves the reason unclear.
7. **Refine the views and poses that matter.** Establish the scene, then use it as a reference for isolated objects and robot poses. Keep lighting, materials, proportions and spatial relationships consistent. Use verified data for calibrated projections, measured results and exact geometry.
8. **Match the graphic to the information.** Use stacked planes for features, strips for tokens, nodes and edges for relations, and projections or viewing cones for spatial evidence. Keep operators compact. Readers should be able to follow the mechanism without deciphering long equations or rows of scores.
9. **Explain dependencies with connections.** Label branch conditions and show which inputs meet. Give each direction of an exchange its own label. Show where feedback returns and when it takes effect. Use leaders or matching identifiers for close-ups and keep labels beside what they explain.
10. **Keep the visual language consistent.** Use English by default. Choose one main typeface, such as Comic Sans MS or Comic Neue for short illustrated labels, or Arial or Times New Roman for dense diagrams. Keep most text near black and reserve color for emphasis. Check that the hierarchy survives in grayscale.
11. **Inspect the rendered figure.** At 25% scale, find the main contribution. Inspect the local operation alone, then cover formulas, scores and long explanations. Compare with references at equal width and check the final print size for cropping, crossings, overlaps and missing glyphs.
12. **Deliver editable parts and revise locally.** Supply a high-resolution PNG, a PDF with vector lines and text, and a source file with editable labels, equations, frames, arrows, nodes and charts. Keep complex artwork replaceable. Edit a label, move a node, save and reopen. Preserve approved elements and recheck affected connectors and crops.

## Getting started

Extract the [current source](https://github.com/ylwhxht/EmbodiedFigMaster/archive/refs/heads/main.zip) and run the installer from its root with Python 3.10 or newer. Omit `--apply` for a preview.

```sh
python tools/install.py --dest "~/.agents/skills" --apply
```

Alternatively, copy the entire `embodied-figmaster` folder to your skills directory. Open a new session and supply the paper or method text.

```text
Use $embodied-figmaster to draw an English system figure for the following paper.
Use only the text. Exclude the original figures and their captions.
Show the observation that changes the robot's decision and what happens next.
Deliver an editable SVG, a PDF and a high-resolution PNG.
```

## Scenes and robot poses

<p align="center">
  <img src="embodied-figmaster/references/both.jpg" height="136" alt="A chair and lamp in the same view">
  <img src="embodied-figmaster/references/chair.png" height="126" alt="Isolated target chair">
  <img src="embodied-figmaster/references/explore.png" height="135" alt="Searching for the target">
  <img src="embodied-figmaster/references/move.png" height="135" alt="Moving toward the target">
</p>

[Art direction](embodied-figmaster/references/art-direction.md) · [Asset prompts](embodied-figmaster/references/asset-prompts.md) · [Production](embodied-figmaster/references/production.md) · [MIT](LICENSE)
