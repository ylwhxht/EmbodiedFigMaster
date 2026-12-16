"""Validate the public file set and skill metadata before packaging."""

import json
import re
import sys
from pathlib import Path

import yaml
from PIL import Image
from install import SKILL

ROOT = Path(__file__).resolve().parents[1]
IMAGE_FORMATS = {".png": "PNG", ".jpg": "JPEG"}
NAME = "EmbodiedFigMaster"
MAINTAINER = "Method Figure contributors"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def release_files():
    """Use an explicit list so unrelated working files never enter a release."""
    entries = text("tools/release-files.txt").splitlines()
    require(len(entries) == len(set(s.casefold() for s in entries)), "Duplicate file")
    files = []
    for entry in entries:
        name = Path(entry)
        require(
            entry
            and not name.anchor
            and ".." not in name.parts
            and name.as_posix() == entry
            and "\\" not in entry,
            f"Unsafe member: {entry}",
        )
        p = ROOT / name
        require(p.is_file() and p.stat().st_size and p.resolve() == p, f"Invalid file: {entry}")
        files.append(p)
    return sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())


def validate():
    files = release_files()
    include = set(files)
    skill = ROOT / SKILL
    require({p for p in files if p.name == "SKILL.md"} == {skill / "SKILL.md"},
            "Only the EmbodiedFigMaster entry point belongs in this package")
    for p in skill.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            require(p in include, f"Unlisted skill file: {p.name}")
    for p in files:
        if p.suffix in IMAGE_FORMATS:
            with Image.open(p) as im:
                require(im.format == IMAGE_FORMATS[p.suffix], f"Invalid image: {p}")
                if skill in p.parents:
                    require(min(im.size) >= 300, f"Invalid reference cutout: {p}")
                else:
                    require(im.width >= 1200, f"Invalid plate: {p}")
                im.verify()
            continue
        content = text(p)
        if p.suffix == ".md":
            require(
                not re.search(
                    r"(?i)[a-z]:[\\/]+users[\\/]|file:///|/Users/[^/]+/|/home/[^/]+/", content
                ),
                f"Private path in {p}",
            )
            for url in re.findall(r"\]\(([^)\n]+)\)", content):
                rel = url.split("#", 1)[0]
                if rel and not rel.startswith(("https://", "http://")):
                    link = (p.parent / rel).resolve()
                    require(link in include, f"Broken link: {p.name} -> {rel}")
                    if skill in p.parents:
                        require(skill in link.parents, f"Outside standalone skill: {rel}")
        elif p.suffix == ".py":
            compile(content, str(p), "exec")
        elif p.suffix in {".yaml", ".yml"}:
            yaml.safe_load(content)
        elif p.suffix == ".json":
            json.loads(content)

    version = validate_skill(skill)
    for folder, path in [(".claude-plugin", [f"./{SKILL}/"]), (".codex-plugin", "./")]:
        plugin = json.loads(text(folder + "/plugin.json"))
        require(
            plugin["skills"] == path
            and plugin["version"] == version
            and plugin["author"]["name"] == MAINTAINER
            and plugin["name"] == SKILL
            and plugin["license"] == "MIT",
            f"Check {folder} metadata",
        )
    interface = json.loads(text(".codex-plugin/plugin.json"))["interface"]
    require(interface["displayName"] == NAME and "$" + SKILL in interface["defaultPrompt"],
            "Check Codex plugin name and invocation")
    return version, files


def validate_skill(skill):
    doc = text(skill / "SKILL.md")
    parts = doc.split("---\n", 2)
    require(len(parts) == 3 and not parts[0] and parts[2].strip(), "Missing skill body or metadata")
    meta = yaml.safe_load(parts[1])
    require(meta["name"] == skill.name and meta["license"] == "MIT", "Wrong skill name or license")
    require(1 <= len(meta["description"].strip()) <= 1024, "Check description length")
    version = meta["metadata"]["version"]
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Expected a stable semantic version")
    require(meta["metadata"]["author"] == MAINTAINER, "Author mismatch")
    require(f"## {version} " in text("CHANGELOG.md"), "Missing changelog entry")
    require(
        text("LICENSE") == text(skill / "LICENSE") and MAINTAINER in text("LICENSE"),
        "Repository and standalone licenses must match",
    )
    ui = yaml.safe_load(text(skill / "agents/openai.yaml"))["interface"]
    require(
        ui["display_name"] == NAME and "$" + skill.name in ui["default_prompt"] and 25 <= len(ui["short_description"]) <= 64,
        "Check Codex UI metadata",
    )
    return version


if __name__ == "__main__":
    try:
        version, files = validate()
    except (ValueError, OSError, KeyError, TypeError, yaml.YAMLError) as exc:
        sys.exit(f"Validation failed: {exc}")
    print(f"Validated {NAME} {version}: {len(files)} release files")
