#!/usr/bin/env python3
"""Build or check three reproducible Bioinformatics Agent Skills release archives."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import stat
import tempfile
import tomllib
import zipfile

import yaml

from skill_inventory import ROOT, skill_directories
from validate_skills import broken_links, local_links, parse_skill


VARIANTS = ("core", "all-skills", "toolkit")
SKILL_DOCUMENTS = ("LICENSE", "INSTALL.md", "docs/compatibility.md")
DOCUMENTS = (*SKILL_DOCUMENTS, "pyproject.toml", "docs/validators.md", "CITATION.cff")
TOOLKIT_SECTION = "\n## Install the toolkit\n"
BINARY_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".npy", ".npz"}
RESOURCE_EXTENSIONS = {
    ".md",
    ".json",
    ".csv",
    ".tsv",
    ".txt",
    ".yaml",
    ".yml",
    ".xml",
    ".fa",
    ".fasta",
    ".fq",
    ".fastq",
    ".bed",
    ".gtf",
    ".gff",
    ".vcf",
    ".sbml",
} | BINARY_EXTENSIONS
TOOLKIT_TREES = (
    ("src/bioskills", {".py"}),
    ("examples", RESOURCE_EXTENSIONS | {".py"}),
    ("recipes/rnaseq", {".R", ".json"}),
    ("schemas", {".json"}),
    ("templates", {".json", ".md"}),
)
REQUIRED_RESOURCES = (
    "src/bioskills/omics.py",
    "src/bioskills/metabolic.py",
    "src/bioskills/__init__.py",
    "src/bioskills/__main__.py",
    "src/bioskills/science.py",
    "src/bioskills/validators.py",
    "src/bioskills/domain_workflows.py",
    "src/bioskills/expanded.py",
    "src/bioskills/aggregation.py",
    "src/bioskills/enrichment.py",
    "src/bioskills/formats.py",
    "src/bioskills/inputs.py",
    "src/bioskills/retrieval.py",
    "examples/expanded/run.py",
    "examples/pseudobulk-to-enrichment/run.py",
    "recipes/rnaseq/run.R",
    "recipes/rnaseq/validation.R",
    "recipes/rnaseq/test-validation.R",
    "recipes/rnaseq/test.R",
    "recipes/rnaseq/install.R",
    "recipes/rnaseq/environment.json",
)
TIMESTAMP = (1980, 1, 1, 0, 0, 0)
FILE_MODE = (stat.S_IFREG | 0o644) << 16


def validate_path(name: str) -> None:
    """Reject traversal and names that extract differently on Windows and POSIX."""
    parts = name.split("/")
    reserved = {"con", "prn", "aux", "nul", "conin$", "conout$"} | {
        f"{prefix}{i}" for prefix in ("com", "lpt") for i in range(1, 10)
    }
    if any(
        not part
        or part in {".", ".."}
        or part.endswith((".", " "))
        or part.split(".")[0].casefold() in reserved
        or any(ord(char) < 32 or char in '\\:<>"|?*' for char in part)
        for part in parts
    ):
        raise ValueError(f"Unsafe or nonportable package path: {name}")
    if any(
        part.casefold().startswith((".env", "credentials", "secrets", "id_rsa", "id_ed25519"))
        or part.casefold() in {".git", ".venv", "auth.json", "tokens.json"}
        or Path(part).suffix.casefold() in {".pem", ".key", ".pfx", ".p12"}
        for part in parts
    ):
        raise ValueError(f"Credential-like or private package path: {name}")


def source_bytes(path: Path) -> bytes:
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Expected a regular, unlinked source file: {path.name}")
    data = path.read_bytes()
    # A bounded pattern check catches common credential formats without logging values.
    if re.search(
        rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|"
        rb"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        rb"sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b|"
        rb"(?i:authorization\s*:\s*bearer\s+[A-Za-z0-9_.-]{20,})",
        data,
    ):
        raise ValueError(f"Credential-like source content: {path.name}")
    # Git may use CRLF on Windows. Normalize text only; preserve binary bytes exactly.
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return data
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def package_files(root: Path, variant: str = "toolkit") -> dict[str, bytes]:
    root = root.resolve()
    if variant not in VARIANTS:
        raise ValueError(f"Unknown release variant: {variant}")
    groups = skill_directories(root)
    toolkit = variant == "toolkit"
    files = {
        name: source_bytes(root / name) for name in (DOCUMENTS if toolkit else SKILL_DOCUMENTS)
    }
    if not toolkit:
        install, separator, _ = files["INSTALL.md"].decode().partition(TOOLKIT_SECTION)
        if not separator:
            raise ValueError("Expected toolkit heading in the installation guide")
        files["INSTALL.md"] = (install.rstrip() + "\n").encode()
    categories = ("core",) if variant == "core" else groups
    for category in categories:
        if not groups[category]:
            raise ValueError(f"No {category} skills discovered")
        for directory in groups[category]:
            skill = directory / "SKILL.md"
            source_bytes(skill)
            meta = parse_skill(skill)
            if meta.get("metadata", {}).get("maturity") != "experimental":
                raise ValueError(f"Expected experimental maturity: {directory.name}")
            for path in sorted(directory.rglob("*")):
                if path.resolve() != path:
                    raise ValueError(f"Linked skill resource: {path.name}")
                relative = path.relative_to(directory)
                if path.is_dir() and relative.parts[0] == "references":
                    continue
                if relative != Path("SKILL.md") and not (
                    len(relative.parts) >= 2
                    and relative.parts[0] == "references"
                    and all(not part.startswith(".") for part in relative.parts)
                    and path.suffix in RESOURCE_EXTENSIONS
                ):
                    raise ValueError(
                        f"Unexpected skill resource: {directory.name}/{relative.as_posix()}"
                    )
                files[path.relative_to(root).as_posix()] = source_bytes(path)
                if path.suffix == ".md" and (errors := broken_links(path, directory)):
                    raise ValueError("Unbundled skill reference: " + errors[0])
    if not toolkit:
        validate_inventory(files)
        validate_links(files)
        return files
    for folder, extensions in TOOLKIT_TREES:
        directory = root / folder
        if directory.resolve() != directory or not directory.is_dir():
            raise ValueError(f"Missing or linked toolkit resource directory: {folder}")
        for path in sorted(directory.rglob("*")):
            if path.resolve() != path:
                raise ValueError(f"Linked toolkit resource: {path.name}")
            if "__pycache__" in path.relative_to(directory).parts:
                continue
            if path.is_dir():
                continue
            if path.suffix not in extensions or path.name.startswith("."):
                raise ValueError(f"Unexpected toolkit resource: {path.name}")
            files[path.relative_to(root).as_posix()] = source_bytes(path)
    missing = set(REQUIRED_RESOURCES) - files.keys()
    if missing:
        raise ValueError("Missing required executable resources: " + ", ".join(sorted(missing)))
    validate_inventory(files)
    validate_links(files)
    validate_commands(files)
    return files


def validate_links(files: dict[str, bytes]) -> None:
    """Check bundled Markdown targets, including links from reference notes."""
    for name, contents in files.items():
        if not name.endswith(".md"):
            continue
        for target in local_links(contents.decode("utf-8")):
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
            if target.startswith("/") or resolved not in files:
                raise ValueError(f"Unbundled or invalid reference in {name}: {target}")


def validate_inventory(files: dict[str, bytes]) -> None:
    for name in files:
        validate_path(name)
    if len({name.casefold() for name in files}) != len(files):
        raise ValueError("Package paths collide on case-insensitive filesystems")


def archive_bytes(files: dict[str, bytes]) -> bytes:
    validate_inventory(files)
    buffer = io.BytesIO()
    # Stored members avoid compression-library differences across Python builds.
    # The curated collection and toolkit are small enough for this ZIP format.
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, contents in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=TIMESTAMP)
            info.create_system = 3
            info.external_attr = FILE_MODE
            archive.writestr(info, contents)
    return buffer.getvalue()


def validate_archive(data: bytes, expected: dict[str, bytes]) -> None:
    """Verify the exact inventory, deterministic bytes and extracted resources."""
    validate_inventory(expected)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.namelist() != sorted(expected) or archive.testzip() is not None:
            raise ValueError("Archive inventory or CRC mismatch")
        for info in archive.infolist():
            if (
                info.date_time != TIMESTAMP
                or info.create_system != 3
                or info.external_attr != FILE_MODE
                or info.compress_type != zipfile.ZIP_STORED
                or info.extra
                or info.comment
                or archive.read(info) != expected[info.filename]
            ):
                raise ValueError(f"Archive content or metadata mismatch: {info.filename}")
        if archive.comment or data != archive_bytes(expected):
            raise ValueError("Archive encoding is not canonical")
        # Inventory equality above admits only the explicitly bundled paths.
        with tempfile.TemporaryDirectory(prefix="bioskills-package-") as directory:
            extracted = Path(directory)
            archive.extractall(extracted)
            actual = {
                path.relative_to(extracted).as_posix(): path.read_bytes()
                for path in extracted.rglob("*")
                if path.is_file()
            }
            if actual != expected:
                raise ValueError("Extracted package differs from the expected files")
            for directories in skill_directories(extracted).values():
                for directory in directories:
                    parse_skill(directory / "SKILL.md")
            validate_links(actual)
            if "pyproject.toml" in actual:
                validate_commands(actual)


def validate_commands(files: dict[str, bytes]) -> None:
    """Ensure Markdown commands naming bundled Python/R scripts resolve at ZIP root."""
    for name, content in files.items():
        if name.endswith(".md"):
            for script in re.findall(
                r"(?:python(?:3(?:\.\d+)?)?|Rscript) ([\w/.-]+\.(?:py|R))",
                content.decode("utf-8"),
            ):
                if script not in files:
                    raise ValueError(f"Unbundled executable command in {name}: {script}")


def release_version(root: Path) -> str:
    version = tomllib.loads(source_bytes(root / "pyproject.toml").decode())["project"]["version"]
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a numeric X.Y.Z project version")
    if str(yaml.safe_load(source_bytes(root / "CITATION.cff"))["version"]) != version:
        raise ValueError("Citation and project versions differ")
    return version


def release_assets(root: Path, version: str) -> dict[str, bytes]:
    assets = {}
    inventory = []
    for variant in VARIANTS:
        files = package_files(root, variant)
        data = archive_bytes(files)
        validate_archive(data, files)
        name = f"bioskills-{variant}-v{version}.zip"
        assets[name] = data
        count = sum(path.endswith("/SKILL.md") for path in files)
        inventory.append({"name": name, "skills": count, "files": len(files), "bytes": len(data)})
        print(f"{name}: {count} skills, {len(files)} files, {len(data)} bytes")
    assets["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(assets.items())
    ).encode()
    assets["RELEASE.json"] = (
        json.dumps(
            {
                "version": version,
                "maturity": "EXPERIMENTAL",
                "clinical_validation": False,
                "archives": inventory,
            },
            indent=2,
        )
        + "\n"
    ).encode()
    return assets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="default: dist/releases/v<version>")
    parser.add_argument("--check", action="store_true", help="compare already generated assets")
    parser.add_argument("--tag", help="require this tag to match the project version")
    args = parser.parse_args(argv)
    try:
        version = release_version(ROOT)
        if args.tag is not None and args.tag != f"v{version}":
            raise ValueError("Release tag and project version differ")
        output = args.output_dir or ROOT / "dist" / "releases" / f"v{version}"
        assets = release_assets(ROOT, version)
        if args.check:
            if not output.is_dir() or {p.name for p in output.iterdir()} != assets.keys():
                raise ValueError("Release output inventory differs")
            for name, data in assets.items():
                if (output / name).read_bytes() != data:
                    raise ValueError(f"Missing or stale release asset: {name}")
        else:
            output.mkdir(parents=True, exist_ok=True)
            for name, data in assets.items():
                # Re-running in the same directory is safe if the bytes agree.
                target = output / name
                if target.exists():
                    if target.read_bytes() != data:
                        raise ValueError(f"Use a clean directory to avoid overwriting {name}")
                else:
                    with target.open("xb") as stream:
                        stream.write(data)
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
