"""Offline structural checks; not a claim of agent behavior or scientific validity."""

from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

import yaml

from skill_inventory import EXPECTED_COUNTS, ROOT, skill_directories

FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


class UniqueLoader(yaml.SafeLoader):
    pass


def mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ValueError(f"duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)


def parse_skill(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)(.*)\Z", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    meta = yaml.load(match[1], Loader=UniqueLoader)
    if not isinstance(meta, dict):
        raise ValueError("frontmatter must be a mapping")
    if set(meta) - FIELDS:
        raise ValueError(f"unsupported fields: {set(meta) - FIELDS}")
    name = meta.get("name")
    if (
        not isinstance(name, str)
        or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
        or len(name) > 64
        or name != path.parent.name
    ):
        raise ValueError("invalid name or directory mismatch")
    for key, limit, required in [("description", 1024, True), ("compatibility", 500, False)]:
        value = meta.get(key)
        if required or key in meta:
            if not isinstance(value, str) or not value.strip() or len(value) > limit:
                raise ValueError(f"invalid {key}")
    for key in ("license", "allowed-tools"):
        if key in meta and not isinstance(meta[key], str):
            raise ValueError(f"{key} must be a string")
    if "metadata" in meta:
        values = meta["metadata"]
        if not isinstance(values, dict) or any(
            not isinstance(k, str) or not isinstance(v, str) for k, v in values.items()
        ):
            raise ValueError("metadata must map strings to strings")
    if not match[2].strip():
        raise ValueError("empty instruction body")
    return meta


def local_links(text):
    """Yield local Markdown destinations, excluding examples and external links."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    inline = re.findall(r"\[[^\]]*\]\(<?([^\s)>]+)>?(?:\s+[^)]*)?\)", text)
    definitions = re.findall(r"(?m)^ {0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?", text)
    for target in inline + definitions:
        url = urlsplit(target)
        if url.scheme not in {"https", "http", "mailto"} and not target.startswith("#"):
            yield unquote(url.path) if not (url.scheme or url.netloc) else target


def broken_links(path, boundary=None):
    errors = []
    for target in local_links(path.read_text(encoding="utf-8")):
        resolved = (path.parent / target).resolve()
        if target and not resolved.exists():
            errors.append(f"{path}: missing {target}")
        elif boundary is not None and (
            Path(target).is_absolute() or not resolved.is_relative_to(boundary)
        ):
            errors.append(f"{path}: reference leaves the individual skill: {target}")
    return errors


def validate(root=ROOT):
    errors = []
    try:
        groups = skill_directories(root)
    except ValueError as exc:
        groups = {}
        errors.append(str(exc))
    checked = set()
    for category, directories in groups.items():
        if len(directories) != EXPECTED_COUNTS[category]:
            errors.append(
                f"Expected {EXPECTED_COUNTS[category]} {category} skills; found {len(directories)}"
            )
        for directory in directories:
            path = directory / "SKILL.md"
            try:
                parse_skill(path)
                for resource in directory.rglob("*.md"):
                    errors.extend(broken_links(resource, directory))
                    checked.add(resource)
            except (ValueError, yaml.YAMLError, OSError) as exc:
                errors.append(f"{path}: {exc}")
    for path in root.rglob("*.md"):
        if path in checked:
            continue
        if any(
            part in {"artifacts", "build", "dist", "__pycache__"}
            for part in path.relative_to(root).parts
        ):
            continue  # Generated evidence/extractions are not repository documentation.
        if not any(
            part.startswith(".") and part != ".agents" and part != ".github"
            for part in path.relative_to(root).parts
        ):
            errors.extend(broken_links(path))
    return sum(map(len, groups.values())), errors


if __name__ == "__main__":
    count, errors = validate()
    print(f"{count} skills checked; {len(errors)} structural/link errors")
    print("\n".join(errors))
    sys.exit(bool(errors))
