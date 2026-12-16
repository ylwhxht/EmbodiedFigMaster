# EmbodiedFigMaster

[中文](README.md) · [Five papers](#five-papers-two-ways-to-draw-each-method) · [What sets it apart](#what-sets-it-apart) · [Drawing principles](#how-we-teach-ai-to-draw) · [Installation](docs/INSTALL.md) · [Editable example](#editable-example) · [Skill](embodied-figmaster/SKILL.md)

**Turn an embodied AI paper into an editable system figure that shows what the robot observed, why it acted and what changed next.**

## Five papers, two ways to draw each method

Each pair uses the same task and scene assets. The upper figure uses [CCF-A-Skills](https://github.com/mikubaka88/CCFA-Skills) (`ccf-figure-table`) to show the model architecture and computations. The lower figure uses **EmbodiedFigMaster** to show what the robot observes, decides and does. Click any poster to view the full-resolution PNG.

<p align="center">
  <a href="docs/comparison/00-Cover.png"><img src="docs/comparison/00-Cover.png" width="400" alt="Cover · OpenVLA action decoding in detail"></a>
  <a href="docs/comparison/01-pi05.png"><img src="docs/comparison/01-pi05.png" width="400" alt="π0.5 · From choosing a subtask to picking up the cup"></a>
</p>

<p align="center">
  <a href="docs/comparison/02-OpenVLA.png"><img src="docs/comparison/02-OpenVLA.png" width="400" alt="OpenVLA · From action tokens to lowering the gripper"></a>
  <a href="docs/comparison/03-GR00T-N1.png"><img src="docs/comparison/03-GR00T-N1.png" width="400" alt="GR00T N1 · Four updates and a sixteen-step grasp"></a>
</p>

<p align="center">
  <a href="docs/comparison/04-Diffusion-Policy.png"><img src="docs/comparison/04-Diffusion-Policy.png" width="400" alt="Diffusion Policy · Predict sixteen steps and execute eight before observing again"></a>
  <a href="docs/comparison/05-VoxPoser.png"><img src="docs/comparison/05-VoxPoser.png" width="400" alt="VoxPoser · Plan a path around the vase to the drawer handle"></a>
</p>

## What sets it apart

We distilled lessons from successive revisions of research figures into a drawing process that different agents can follow independently.

- **Teach visual style through examples.** The agent studies two illustrated modules to see how typography, color and nested frames organize detailed artwork, scene images and technical annotations. [See the visual studies](embodied-figmaster/references/visual-design.md)
- **Give each mechanism a visual form.** Viewing cones and projections explain spatial relationships. Aligned patches and stacked features show fusion. Poses and trajectories illustrate actions, while timelines and before-and-after views reveal predictions and state updates. [Explore the drawing techniques](embodied-figmaster/references/decisions.md)
- **Make each core module readable on its own.** Names, short descriptions and main arrows tell the overall story. A closer look at any core module reveals its input, the evidence behind a decision, the operation and its result.
- **Keep the style consistent and the layout flexible.** The paper’s dependencies determine the main path, branches, close-ups and feedback loops. The contribution determines what gets space. No fixed task banner, module count or column layout is required.
- **Test finished figures with independent readers.** We give a fresh agent only the skill and paper text. We compare the result with references at equal width, inspect individual modules, hide labels and check grayscale. Another agent reads the figure without seeing the paper. When readers misinterpret a step, we revise the general guidance and repeat the test in a fresh session. [Read the validation procedure](CONTRIBUTING.md#独立出图验证)

Each figure comes with a grouped SVG, a vector PDF and a high-resolution PNG so collaborators can revise the artwork directly.

## How we teach AI to draw

These twelve instructions draw on repeated figure revisions and two rounds of independent blind testing. You can send them to an AI along with your paper, even without installing the skill.

**Design priorities**　Technical accuracy › clarity of the contribution › layout and page fit › artwork and visual hierarchy › secondary details

1. **Locate the change the paper introduces.** Read the title, abstract, introduction and method. Identify when the previous approach struggles, where the new mechanism intervenes, what changes and which step uses the result. Distinguish training from inference and current reads from later updates. Omit unsupported details.
2. **Design for a quick read and a closer look.** Pair each module name with a short phrase describing its action. Readers should be able to follow the method from headings and main arrows alone, then inspect any core module to see the evidence behind the decision. Carry a revealing example through related modules.
3. **Learn the style from references and the layout from the paper.** Inspect the lettering, palette, line work, nested frames, artwork and balance of images and text. Let dependencies determine close-ups, comparisons, branches and loops. Choose the placement of the task, module count and columns afresh. Start in 16∶9 landscape unless a specified format or approved draft takes precedence.
4. **Show which elements belong together.** Align related objects, operations and labels. Leave space between groups for connections. Use light fills and outlines where a boundary helps, and nest each operation within the module it belongs to. The grouping should still be clear without the fills.
5. **Give space to the hardest inference.** Condense routine networks and preprocessing into familiar shapes or brief names. Enlarge the intermediate operation readers would otherwise have to infer. Use close-ups and matched comparisons. Keep directly comparable views at the same scale and size other steps by importance.
6. **Make each core module readable on its own.** Draw the object, its initial state, the evidence, the operation and the result. Connect the result to its next use. Try changing the example. If only the opening and closing photos need to change, check whether the middle omits the evidence that drove the decision.
7. **Create the views and poses the figure needs.** Establish a view that reveals the key relationship, then use it to create transparent cutouts and poses. Match shape, materials, lighting and scale. Show actions through gaze, joint positions and contact points. Keep paths, callouts and labels on vector layers. Identify synthetic scenes and substantiate measurements and calibration with data.
8. **Choose a visual form for each mechanism.** Use plans, viewing cones or projections for spatial relationships, aligned patches and stacked features for fusion, and ghost outlines and paths for motion. Align predictions by execution time. Show state changes in a shared frame. Keep equations local to operations so readers can follow the method without studying tables of scores.
9. **Trace each action back to its inputs.** Start a connector at a shared bracket when the whole group contributes, or at the specific item when only that item matters. Label branch conditions and identify what travels in each direction. Return feedback to the step that reads it next. Use plain leaders for close-ups and distinguish illustrative crops from model detections or attention maps.
10. **Use consistent type and resolve ambiguity early.** Default to English and one primary typeface. Try Comic Sans MS or Comic Neue for illustrated figures, or Arial or Times New Roman for dense text. Keep body text near black and color a few headings. Avoid repeated “One …” and “Two …” titles. Identify action components, query times, execution times and weight order where they first appear.
11. **Test the rendered figure with a fresh reader.** At 25% scale, trace the main path. Compare references at equal width and inspect each core module in isolation. Hide labels, formulas and scores to see if the change and its cause remain visible. Check hierarchy in grayscale, then inspect cropping, overlaps, crossings and glyphs at print size. Ask a reader or independent agent who has not seen the paper to explain the figure. Record the first misreading.
12. **Revise locally and deliver editable parts.** Preserve approved design choices. Fix the source of the misreading and recheck nearby connections, labels and crops. Supply a high-resolution PNG, a PDF with selectable text and vector lines, and a grouped source file. Keep text, equations, frames, arrows, nodes and charts independently editable and artwork replaceable. Change a label, move a node, save and reopen.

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

## Editable example

[![The parcel blocks passage A but fits through B](docs/clearance.png)](docs/clearance.svg)

[Editable SVG](docs/clearance.svg) · [Drawing code](embodied-figmaster/scripts/illustrated.py)

## Scenes and robot poses

<p align="center">
  <img src="embodied-figmaster/references/both.jpg" height="136" alt="A chair and lamp in the same view">
  <img src="embodied-figmaster/references/chair.png" height="126" alt="Isolated target chair">
  <img src="embodied-figmaster/references/explore.png" height="135" alt="Searching for the target">
  <img src="embodied-figmaster/references/move.png" height="135" alt="Moving toward the target">
</p>

Choose the spatial relationship or action to explain, then create the views and transparent cutouts it needs. Keep labels, arrows, nodes and annotations editable, and make each illustration replaceable.

[Art direction](embodied-figmaster/references/art-direction.md) · [Asset prompts](embodied-figmaster/references/asset-prompts.md) · [Production](embodied-figmaster/references/production.md) · [MIT](LICENSE)
