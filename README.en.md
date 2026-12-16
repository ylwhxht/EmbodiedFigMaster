# EmbodiedFigMaster

[中文](README.md) · [Download 1.4.0](https://github.com/ylwhxht/EmbodiedFigMaster/releases/download/v1.4.0/embodied-figmaster-1.4.0.zip) · [Prompt examples](#prompt-examples) · [Compare figures](#method-figure-comparison) · [What sets it apart](#what-sets-it-apart) · [Drawing principles](#how-we-teach-ai-to-draw) · [Installation](docs/INSTALL.md) · [Editable example](#editable-example) · [Skill](embodied-figmaster/SKILL.md)

**Turn an embodied AI paper into an editable system figure that shows what the robot observed, why it acted and what changed next.**

## Method figure comparison

Each pair uses the same task and scene assets. The first figure comes from the **EmbodiedFigMaster 1.4.0** test run. The second was drawn with `ccf-figure-table` from [CCF-A-Skills](https://github.com/mikubaka88/CCFA-Skills). Click either figure for the full-resolution PNG.

[SuperNav](#supernav)　·　[ACT](#act)　·　[OpenVLA](#openvla)

### SuperNav

**EmbodiedFigMaster** Glass blocks the direct route. In the center panel, the target moves from the orange point on the sofa to the green point in the doorway.

[![SuperNav · EmbodiedFigMaster · Two views mark the red sofa behind glass and the doorway](docs/comparison/supernav/embodiedfigmaster.png)](docs/comparison/supernav/embodiedfigmaster.png)

**CCF-A-Skills** The bottom row traces how feedback from a blocked move leads to a new navigation command.

[![SuperNav · CCF-A-Skills · View selection, motion execution and feedback after a blocked move](docs/comparison/supernav/ccf-a-skills.png)](docs/comparison/supernav/ccf-a-skills.png)

### ACT

**EmbodiedFigMaster** Read across the orange row. Three predictions for time *t* show slightly different wrist poses as the right arm presses the battery into the remote.

[![ACT · EmbodiedFigMaster · Right wrist poses aligned across the orange row during battery insertion](docs/comparison/act/embodiedfigmaster.png)](docs/comparison/act/embodiedfigmaster.png)

**CCF-A-Skills** Read down the orange column. For the three predictions at time *t*, the weights on the right give earlier predictions more influence.

[![ACT · CCF-A-Skills · An orange column of overlapping predictions and the temporal ensemble weights](docs/comparison/act/ccf-a-skills.png)](docs/comparison/act/ccf-a-skills.png)

### OpenVLA

**EmbodiedFigMaster** The tabletop and initial gripper pose stay the same. The gripper reaches left for the eggplant and right for the red bottle.

[![OpenVLA · EmbodiedFigMaster · The gripper reaches left for the eggplant or right for the red bottle](docs/comparison/openvla/embodiedfigmaster.png)](docs/comparison/openvla/embodiedfigmaster.png)

**CCF-A-Skills** Both instructions share the same visual features. Follow action tokens *k* and *m* through the lateral bins to see how each reach is decoded.

[![OpenVLA · CCF-A-Skills · Shared visual encoding and lateral action decoding for two instructions](docs/comparison/openvla/ccf-a-skills.png)](docs/comparison/openvla/ccf-a-skills.png)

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

[Download EmbodiedFigMaster 1.4.0](https://github.com/ylwhxht/EmbodiedFigMaster/releases/download/v1.4.0/embodied-figmaster-1.4.0.zip). Extract the archive and place the entire `embodied-figmaster` folder in `~/.agents/skills/`. Start a new chat, attach the paper and use `$embodied-figmaster` with a [drawing prompt](#prompt-examples).

**Upgrading an existing installation?** Extract the [current source](https://github.com/ylwhxht/EmbodiedFigMaster/archive/refs/heads/main.zip) and run this command from the repository root with Python 3.10 or newer. Use the directory that holds your existing skill. The installer backs up the previous version before replacing it.

```sh
python tools/install.py --dest "~/.agents/skills" --upgrade --apply
```

If the style looks different, check that the agent loaded version 1.4.0 and opened both studies linked below. Copying just `SKILL.md` leaves out the studies, drawing guides and export tools. See the [installation guide](docs/INSTALL.md) for other locations, fonts and export dependencies.

## Prompt examples

Start a new chat, attach one paper as a PDF or paste its text, then copy the prompt below. For detailed scenes and poses, the agent needs tools to view images, create individual assets and export vector artwork. The two studies, [appearance and identity](embodied-figmaster/references/landmark.png) and [contact and correction](embodied-figmaster/references/contact.png), come with the skill.

```text
Use $embodied-figmaster to draw a 16∶9 landscape method overview in English for the
paper I supplied. Read the title, abstract, introduction and method text. Skip the
paper’s figures and captions.

Before drawing, open references/landmark.png and references/contact.png in the skill
with an image viewer. Study how the scenes, close-ups, actions and annotations fit
together. Match the type, colors, line work and level of detail. Choose the layout and
modules to suit this paper. Do not reuse the artwork from the studies.

Choose a concrete task from the paper. Readers should be able to follow the method from
the module names and a short description of each. Draw the hardest step first. Check
whether a reader can see why the robot acts as it does before assembling the rest of the
figure. Inside each relevant module, show what the robot can observe, what it compares
or computes and the resulting action. Familiar networks can be named briefly. Separate
training from execution. Identify synthetic scenes and actions as illustrations in the
caption.

Use image tools to create the scene first. Use it as a reference for transparent cutouts
of the objects and robot poses. Assemble the figure with vector tools. Use one typeface
throughout, such as Comic Sans MS or Comic Neue for an illustrated figure. Keep text
near black and reserve color for a few headings. Keep labels, arrows, paths and nodes
individually editable. Do not generate the whole figure as a bitmap. Open the exported
figure. Is the key change clear with equations and scores hidden? Can readers follow the
arrows at reduced size? Fix any issues before delivering a high-resolution PNG, a vector
PDF, a grouped editable SVG and a short caption.
```

**If you have a specific question in mind, add a sentence about it.** The following examples were written after looking at the finished drawings. Pick the one that fits your paper.

**OpenVLA**

```text
Keep the initial gripper pose and the tabletop scene fixed. Show an eggplant, a red
bottle and a pot. Compare instructions to put either the eggplant or the bottle in the
pot. Trace the lateral action token to its bin and show which way the gripper moves in
each trial.
```

**ACT**

```text
Use two arms inserting a battery into a remote. Pick an execution time and align the
right wrist poses predicted for that instant by successive queries. Show how the
weighted predictions determine the current joint target, with the left arm steadying the
remote and the right pressing the battery in.
```

**SuperNav**

```text
A robot sees a red sofa through glass but cannot approach it directly. Mark the initial
target point and the revised point in the doorway. Show how feedback from the blocked
move informs the next decision. Connect the new point to the executor. The detour is an
illustrative example.
```

<details>
<summary>What prompt did the three runs actually use?</summary>

We tested OpenVLA, ACT and SuperNav in separate fresh sessions. The main skill instructions, both teaching images and drawing scripts match the public 1.4.0 release. Each folder initially contained the complete `embodied-figmaster/` directory and `method.txt` with the paper text stripped of figures and captions. Each agent chose its own task and layout. Here is an English translation of the [original Chinese prompt](README.md#prompt-示例), with a placeholder for the working directory.

```text
Use $embodied-figmaster to draw an English method overview for the paper in method.txt.
Deliver the complete figure package. Your working directory is {working directory}. Use
only embodied-figmaster/SKILL.md, its bundled resources and method.txt in that
directory. Work and save outputs there. Do not access other projects, conversations,
external papers, web resources, previous images or other drawing skills. Do not
delegate. You may use local runtimes and built-in tools and read or write assets newly
generated for this task. Report the output paths and any checks you could not complete.
```

Version 1.4.0 asks the agent to open the studies, create individual assets and inspect the finished figure. In the three runs, each agent worked from paper text and used image tools to create scenes and robot poses. Available tools, fonts and the example chosen can affect the result.

</details>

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
