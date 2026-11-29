"""Locate skill sources without confusing their location with host discovery."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOTS = {
    "core": Path(".agents/skills"),
    "optional": Path("optional-skills"),
    "maintainer": Path("docs/maintainers"),
}
EXPECTED_COUNTS = {"core": 7, "optional": 9, "maintainer": 1}


def skill_directories(root: Path) -> dict[str, list[Path]]:
    root = root.resolve()
    groups = {}
    names = set()
    for category, relative in SKILL_ROOTS.items():
        folder = root / relative
        if folder.resolve() != folder or folder.is_symlink():
            raise ValueError(f"Linked skill root: {relative.as_posix()}")
        if not folder.exists() and category != "core":
            groups[category] = []
            continue
        if not folder.is_dir():
            raise ValueError(f"Missing skill root: {relative.as_posix()}")
        directories = sorted(folder.iterdir())
        for path in directories:
            skill = path / "SKILL.md"
            if (
                path.resolve() != path
                or not path.is_dir()
                or not skill.is_file()
                or skill.is_symlink()
            ):
                raise ValueError(f"Expected a skill directory: {path.relative_to(root).as_posix()}")
            if path.name.casefold() in names:
                raise ValueError(f"Duplicate skill: {path.name}")
            names.add(path.name.casefold())
        groups[category] = directories
    return groups
