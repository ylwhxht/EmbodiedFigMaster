# EmbodiedFigMaster

[中文](README.md) · [Installation](docs/INSTALL.md) · [Skill](embodied-figmaster/SKILL.md) · [Drawing principles](embodied-figmaster/references/principles.md)

**Turn an embodied AI method into an editable figure that shows what a robot observed, why it acted and what changed next.**

Why would a delivery robot skip the shorter route? Draw the load and the openings to scale. The hatched regions show where the parcel would hit the shelves. The route choice follows from the clearance check.

[![The parcel blocks passage A but fits through B](docs/clearance.png)](docs/clearance.svg)

[Editable SVG](docs/clearance.svg) · [Drawing code](embodied-figmaster/scripts/illustrated.py)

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

## How the skill approaches a figure

- **Organize the figure around the decision.** Trace an observation to a change in a map, a navigation plan or a manipulation action. Compress routine components into labels and show the evidence at the point of intervention.
- **Make the mechanism visible.** Show where the view is blocked or when a grasp slips. Put the condition at the branch, the action next to the robot and the new observation on the return path. Retain numbers that affect the decision.
- **Separate art from annotations.** Create only the camera views, isolated objects and poses needed for the example. Keep measurements grounded in the paper. Label synthetic scenes as illustrations.
- **Check what survives editing.** Review the thumbnail, grayscale and print-size figure. Keep labels, connectors, nodes and technical marks editable, with complex artwork on separate replaceable layers.

<p align="center">
  <img src="embodied-figmaster/references/both.jpg" height="136" alt="A chair and lamp in the same view">
  <img src="embodied-figmaster/references/chair.png" height="126" alt="Isolated target chair">
  <img src="embodied-figmaster/references/explore.png" height="135" alt="Searching for the target">
  <img src="embodied-figmaster/references/move.png" height="135" alt="Moving toward the target">
</p>

[Art direction](embodied-figmaster/references/art-direction.md) · [Asset prompts](embodied-figmaster/references/asset-prompts.md) · [Production](embodied-figmaster/references/production.md) · [MIT](LICENSE)
