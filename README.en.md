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

These twelve principles grew out of figure revisions and two rounds of blind testing. You can send them to an AI along with your paper, even without installing the skill.

The figure needs to be accurate and show what the paper contributes. Then we consider how the layout fits the page and how much detail the illustrations need. If space is tight, secondary details can stay in the text.

1. **Readers should be able to see where the paper improves on earlier work.** The title, abstract, introduction and method section help establish when the earlier approach runs into trouble, which step changes and where its result is used. Distinguish training from inference. An observation made after a robot acts can inform its next decision, but it cannot explain the action it just took. Leave out details the paper does not establish.
2. **A method figure should work at different levels of detail.** Reading the module names and a brief description of each should give readers a sense of the whole method. If a particular step interests them, the illustration inside that module should explain how it works. A shared example helps readers track what changes from one module to the next.
3. **The layout depends on how the method works.** Some methods fit a short row of abbreviated module names with a closer look at selected modules underneath. Others are easier to understand with two branches side by side. A reference figure can suggest typefaces, colors, nested frames, illustration detail and ways to combine text and images. The number of columns and the placement of the task description can vary. New figures usually use a 16∶9 landscape canvas. Follow any specified dimensions and keep an approved layout when revising.
4. **Spacing should make groups easy to recognize.** Illustrations, labels and annotations within a module sit close together, with more space between modules. Even with the fills and borders removed, readers should see which parts belong together. When every item is spaced evenly across the page, it becomes hard to skim the figure as described above.
5. **The contribution deserves a concrete illustration. Familiar steps can take less space.** Related preprocessing steps often fit under a single name and icon. That leaves room to illustrate what actually happens inside the new module. Matching the size of every panel is useful for direct comparisons but rarely necessary for an entire method.
6. **Each core module should make sense on its own.** Suppose a robot needs a clear view of a chair. Circling its chosen position leaves the reader wondering why it went there. A floor plan showing sight lines from both candidate positions, paired with the corresponding views, reveals that a plant blocks the closer view. Moving a little to the side brings more of the seat into view.
7. **Only the views and poses that appear in the figure need to be made in detail.** For a robot picking up a cup, readers need to see how the gripper approaches the cup and where it makes contact. Modeling the entire room adds little. Once the scene is ready, use it as a reference for transparent cutouts and robot poses with consistent materials, scale and lighting. Identify synthetic illustrations and base measurements and camera calibration on real data.
8. **The right visual depends on what readers need to understand.** A floor plan with sight lines explains occlusion. Aligned patches show which features are combined. To compare successive predictions, line up actions scheduled for the same execution time. Two poses and a trajectory show how a robot moves. Short mathematical symbols can clarify individual operations. Readers should be able to follow the process without working through an equation or a table of scores.
9. **The logic should be clear both within and between modules.** Readers should never have to guess which image or action a caption describes. Arrows between modules show what passes from one step to the next. If the next module receives just one of several candidate images, the arrow should start at the selected image. Label the condition for each branch and connect feedback to the step that uses it in the next round.
10. **A figure needs a consistent typeface and palette, but different figures can have different styles.** Labels are in English by default. Comic Sans MS or Comic Neue can work well for illustrated figures with little text. Arial or Times New Roman suit denser diagrams. Keep most text near black, reserve color for a few headings and adjust border contrast to the background. Vague headings that start with “One…” or “Two…” say little. Make clear whether a number counts predictions or steps per prediction.
11. **Readers who know the paper often fill in missing steps without realizing it.** Ask someone unfamiliar with the paper or an independent agent to explain the figure alone. Notice where their account first differs from the method. At 25% scale, can they follow the main path? Can they see the key change with labels, equations and scores hidden? Check emphasis in grayscale, compare references at equal width and inspect the figure at print size for clipping, crossed lines, overlapping text and missing characters.
12. **Coauthors should be able to keep working on the source file.** Group elements by module while keeping text, equations, boxes, arrows, nodes and charts individually editable. Scenes and robots should be replaceable. Preserve approved parts when revising and check nearby connections, labels and crops after each change. Try editing a label and moving a node, then save and reopen the file. Include a high-resolution PNG and a PDF that retains text and vector lines alongside the source.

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
