"""Check portable ZIP layout, deterministic builds, freshness and safe contents offline."""

import io
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sysconfig
import tomllib
import venv
import zipfile

import jsonschema
import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def packager(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    import package_skills

    return package_skills


@pytest.fixture
def collection(tmp_path, packager):
    for name in ("first-skill", "second-skill"):
        directory = tmp_path / ".agents/skills" / name
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: Test a skill.\n"
            "metadata:\n  maturity: experimental\n---\n"
            "Read [method notes](references/methods.md).\n",
            encoding="utf-8",
        )
        reference = directory / "references/methods.md"
        reference.parent.mkdir()
        reference.write_text("# Methods\n\nA reference with Unicode →.\n", encoding="utf-8")
    for folder, name in (("optional-skills", "extra-skill"), ("docs/maintainers", "author-skill")):
        directory = tmp_path / folder / name
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: Test a skill.\n"
            "metadata: {maturity: experimental}\n---\nDo the task.\n"
        )
    (tmp_path / "INSTALL.md").write_text(
        "Install the collection. [License](LICENSE).\n\n## Install the toolkit\nToolkit steps.\n"
    )
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "9.8.7"\n')
    (tmp_path / "CITATION.cff").write_text('version: "9.8.7"\n')
    (tmp_path / "LICENSE").write_text("Fixture license\n")
    for name in (
        *packager.DOCUMENTS,
        *packager.REQUIRED_RESOURCES,
        "src/bioskills/example.py",
        "examples/example.py",
        "recipes/rnaseq/run.R",
        "schemas/check.schema.json",
        "templates/check.json",
    ):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text("Fixture resource\n")
    return tmp_path


@pytest.mark.parametrize("variant", ["core", "all-skills", "toolkit"])
def test_release_inventory_and_extraction(packager, variant, tmp_path):
    from skill_inventory import SKILL_ROOTS

    files = packager.package_files(ROOT, variant)
    in_archive = {
        category: {name for name in files if name.startswith(prefix.as_posix() + "/")}
        for category, prefix in SKILL_ROOTS.items()
    }
    expected_counts = {"core": 7, "optional": 0, "maintainer": 0}
    if variant != "core":
        expected_counts.update(optional=9, maintainer=1)
    for category, count in expected_counts.items():
        assert sum(name.endswith("/SKILL.md") for name in in_archive[category]) == count
        if count:
            source_root = ROOT / SKILL_ROOTS[category]
            assert in_archive[category] == {
                p.relative_to(ROOT).as_posix() for p in source_root.rglob("*") if p.is_file()
            }
    expected = set().union(*in_archive.values(), packager.SKILL_DOCUMENTS)
    if variant == "toolkit":
        expected.update(packager.DOCUMENTS)
        expected.update(
            p.relative_to(ROOT).as_posix()
            for folder, _ in packager.TOOLKIT_TREES
            for p in (ROOT / folder).rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        )
    assert set(files) == expected
    assert sum(name.endswith("/references/methods.md") for name in files) == 3
    data = packager.archive_bytes(files)
    packager.validate_archive(data, files)
    assert not subprocess.check_output(["git", "ls-files", "*.zip"], cwd=ROOT).strip()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(tmp_path)
    # A host sees only the core folders. Install every skill separately into
    # an empty project directory and test portal-free reference resolution.
    default = tmp_path / ".agents/skills"
    assert len(list(default.glob("*/SKILL.md"))) == 7
    for entries in in_archive.values():
        for name in entries:
            if not name.endswith("/SKILL.md"):
                continue
            source = (tmp_path / name).parent
            copy = tmp_path / "isolated" / source.name
            shutil.copytree(source, copy)
            assert packager.parse_skill(copy / "SKILL.md")["name"] == copy.name
            for resource in copy.rglob("*.md"):
                assert packager.broken_links(resource, copy.resolve()) == []


def test_new_skill_is_discovered_without_a_packaging_list(packager, collection):
    directory = collection / ".agents/skills/new-skill"
    directory.mkdir()
    (directory / "SKILL.md").write_text(
        "---\nname: new-skill\ndescription: A new valid skill.\n"
        "metadata: {maturity: experimental}\n---\nDo the task.\n"
    )
    files = packager.package_files(collection)
    assert sum(name.endswith("/SKILL.md") for name in files) == 5
    assert ".agents/skills/new-skill/SKILL.md" in files


def test_build_ignores_filesystem_order_and_text_newlines(packager, collection):
    files = packager.package_files(collection)
    first = packager.archive_bytes(files)
    assert first == packager.archive_bytes(dict(reversed(list(files.items()))))
    for name in files:
        path = collection / name
        path.write_bytes(files[name].replace(b"\n", b"\r\n"))
        path.touch()
    rebuilt = packager.archive_bytes(packager.package_files(collection))
    assert first == rebuilt
    packager.validate_archive(rebuilt, files)


@pytest.mark.parametrize(
    "change",
    ["skill", "reference", "install", "license", "script", "dependency", "missing-zip", "checksum"],
)
def test_freshness_check_detects_stale_inputs(packager, collection, monkeypatch, change):
    monkeypatch.setattr(packager, "ROOT", collection)
    assert packager.main([]) == 0
    assert packager.main(["--check"]) == 0
    output = collection / "dist/releases/v9.8.7"
    targets = {
        "skill": ".agents/skills/first-skill/SKILL.md",
        "reference": ".agents/skills/first-skill/references/methods.md",
        "install": "INSTALL.md",
        "license": "LICENSE",
        "script": "src/bioskills/example.py",
        "dependency": "pyproject.toml",
        "checksum": "dist/releases/v9.8.7/SHA256SUMS",
    }
    archive = output / "bioskills-toolkit-v9.8.7.zip"
    if change == "missing-zip":
        archive.unlink()
    else:
        with (collection / targets[change]).open("a", encoding="utf-8") as stream:
            stream.write("An updated instruction.\n")
    with pytest.raises(SystemExit) as failure:
        packager.main(["--check"])
    assert failure.value.code == 1


def test_broken_reference_and_escape_are_rejected(packager, collection):
    skill = collection / ".agents/skills/first-skill/SKILL.md"
    (collection / "outside.md").write_text("Outside the package.")
    with skill.open("a", encoding="utf-8") as stream:
        stream.write("[outside](../../../outside.md)\n")
    with pytest.raises(ValueError, match="Unbundled"):
        packager.package_files(collection)


def test_links_from_reference_files_are_checked(packager, collection):
    reference = collection / ".agents/skills/first-skill/references/methods.md"
    reference.write_text("[notes][missing]\n\n[missing]: missing-notes.md\n")
    with pytest.raises(ValueError, match="missing-notes.md"):
        packager.package_files(collection)


@pytest.mark.parametrize("unwanted", ["credentials.pem", ".env", "__pycache__/cached.pyc"])
def test_unexpected_skill_resources_fail_the_build(packager, collection, unwanted):
    path = collection / ".agents/skills/first-skill/references" / unwanted
    path.parent.mkdir(exist_ok=True)
    path.write_text("This content must not enter the archive.")
    with pytest.raises(ValueError, match="Unexpected skill resource|Credential-like"):
        packager.package_files(collection)


def test_unrelated_repository_content_is_excluded(packager, collection):
    expected = packager.package_files(collection)
    for name in (".env", ".git/config", "tests/test_x.py", "evals/reports/run.json"):
        path = collection / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("Excluded content.")
    assert packager.package_files(collection) == expected


def test_invalid_skill_is_reported_instead_of_silently_omitted(packager, collection):
    skill = collection / ".agents/skills/first-skill/SKILL.md"
    skill.write_text("---\nname: wrong-name\ndescription: Test\n---\nBody\n")
    with pytest.raises(ValueError, match="directory mismatch"):
        packager.package_files(collection)


@pytest.mark.parametrize(
    "tamper", ["missing", "unexpected", "duplicate", "content", "metadata", "truncated"]
)
def test_archive_integrity_rejects_changes(packager, collection, tamper):
    expected = packager.package_files(collection)
    data = packager.archive_bytes(expected)
    if tamper == "truncated":
        data = data[:-30]
    else:
        buffer = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(buffer, "w") as target:
            for index, info in enumerate(source.infolist()):
                if index == 0 and tamper == "missing":
                    continue
                body = source.read(info)
                if index == 0 and tamper == "content":
                    body = b"tampered"
                if index == 0 and tamper == "metadata":
                    info.date_time = (2020, 1, 1, 0, 0, 0)
                target.writestr(info, body)
            if tamper == "unexpected":
                target.writestr("../unexpected.txt", b"unexpected")
            elif tamper == "duplicate":
                with pytest.warns(UserWarning, match="Duplicate name"):
                    target.writestr("INSTALL.md", expected["INSTALL.md"])
        data = buffer.getvalue()
    with pytest.raises((ValueError, zipfile.BadZipFile)):
        packager.validate_archive(data, expected)


def test_toolkit_extracts_installs_and_first_use_executes(packager, tmp_path):
    tmp_path = tmp_path.resolve()
    files = packager.package_files(ROOT)
    archive = packager.archive_bytes(files)
    packager.validate_archive(archive, files)
    assert not any(
        name.startswith(("tests/", "evals/reports/", ".git/", "scripts/")) for name in files
    )
    assert not any(name.startswith("evals/") for name in files)
    extracted = tmp_path / "toolkit"
    with zipfile.ZipFile(io.BytesIO(archive)) as zip_file:
        zip_file.extractall(extracted)
    for name, content in files.items():
        if name.endswith(".md"):
            for script in re.findall(
                r"(?:python|Rscript) ([\w/-]+\.(?:py|R))", content.decode("utf-8")
            ):
                assert (extracted / script).is_file(), (name, script)
    # Reuse installed third-party dependencies for an offline test, but install
    # this distribution normally in a new venv. -I ignores repository PYTHONPATH.
    # CI also installs all dependencies into a fully isolated, clean environment.
    environment = tmp_path / "installed"
    venv.EnvBuilder(with_pip=True).create(environment)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTHON")}
    env.update(
        PYTHONUTF8="1",
        PIP_NO_INDEX="1",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
        XDG_CACHE_HOME=str(tmp_path / "cache"),
        MPLCONFIGDIR=str(tmp_path / "mpl"),
    )
    installed_site = Path(
        subprocess.check_output(
            [str(python), "-I", "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
            text=True,
            env=env,
            cwd=extracted,
        ).strip()
    )
    # Add dependency files only. Unlike addsitedir, a path line does not execute
    # the parent environment's editable-install .pth hooks into the repository.
    (installed_site / "offline-dependencies.pth").write_text(
        sysconfig.get_path("purelib") + "\n", encoding="utf-8"
    )

    def run(*args, code=0):
        result = subprocess.run(
            [str(python), "-I", *args],
            cwd=extracted,
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        assert result.returncode == code, result.stdout + result.stderr
        return result

    run(
        "-m",
        "pip",
        "install",
        "--no-index",
        "--no-deps",
        "--no-build-isolation",
        "--ignore-installed",
        ".",
    )
    probe = run(
        "-c",
        "import bioskills, importlib, json; from pathlib import Path; "
        "names=['science','validators','expanded','retrieval','domain_workflows','inputs','aggregation','enrichment','formats']; "
        "print(json.dumps([str(Path(bioskills.__file__).resolve())] + "
        "[str(Path(importlib.import_module('bioskills.'+n).__file__).resolve()) for n in names]))",
    )
    assert all(Path(path).is_relative_to(environment) for path in json.loads(probe.stdout))
    names = (
        "check_counts",
        "check_sample_ids",
        "check_design_rank",
        "check_replication",
        "check_fba_status",
        "check_leakage",
        "check_enrichment_background",
    )
    help_output = run("-m", "bioskills", "--help").stdout
    for name in names:
        assert name in help_output
        run("-m", "bioskills", name, "--help")
    run("examples/expanded/run.py", "--output", "first-use")
    assert (extracted / "first-use/pseudobulk.csv").is_file()
    assert (extracted / "first-use/results.json").is_file()
    assert (extracted / "first-use/analysis_run.json").is_file()
    evidence = json.loads((extracted / "first-use/analysis_run.json").read_bytes())
    schema = json.loads((extracted / "schemas/analysis_run.schema.json").read_bytes())
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(
        evidence
    )
    assert evidence["exit_status"] == 0
    assert evidence["git_revision"] is None
    for item in evidence["inputs"] + evidence["outputs"]:
        path = Path(item["path"])
        assert hashlib.sha256((extracted / path).read_bytes()).hexdigest() == item["sha256"]
        assert not (extracted / path).resolve().is_relative_to(ROOT / "src")
    result = json.loads((extracted / "first-use/results.json").read_bytes())
    assert result["synthetic"] is True
    assert len(result["ora"]["results"]) == 2
    config = extracted / "counts-config.json"
    config.write_text(
        json.dumps(
            {
                "scale": "raw_counts",
                "organism": "synthetic",
                "reference": "v1",
                "count_generation": "Poisson seed731",
            }
        )
    )
    run(
        "-m",
        "bioskills",
        "check_counts",
        "--input",
        "first-use/pseudobulk.csv",
        "--config",
        str(config),
        "--output",
        "count-check.json",
    )
    report_schema = json.loads((extracted / "schemas/validator_report.schema.json").read_bytes())
    report = json.loads((extracted / "count-check.json").read_bytes())
    jsonschema.validate(report, report_schema)
    assert report["status"] == "PASS"
    config.write_text(
        json.dumps(
            {
                "scale": "TPM",
                "organism": "synthetic",
                "reference": "v1",
                "count_generation": "scientifically invalid declared input",
            }
        )
    )
    run(
        "-m",
        "bioskills",
        "check_counts",
        "--input",
        "first-use/pseudobulk.csv",
        "--config",
        str(config),
        "--output",
        "invalid-check.json",
        code=2,
    )
    invalid = json.loads((extracted / "invalid-check.json").read_bytes())
    jsonschema.validate(invalid, report_schema)
    assert invalid["status"] == "FAIL"
    for script, args in (
        ("examples/bulk-rnaseq/run.py", ["--output", "bulk-output"]),
        ("examples/multiomics/run.py", ["--output", "multiomics-output"]),
        ("examples/domain-recipes/run.py", ["multiomics", "--output", "cross-view-output"]),
        ("examples/public-metadata/run.py", ["geo", "GSE12345", "--output", "metadata-plan.json"]),
    ):
        run(script, *args)
    for name in ("run.R", "test.R", "install.R", "environment.json"):
        assert (extracted / "recipes/rnaseq" / name).is_file()
    project = tomllib.loads((extracted / "pyproject.toml").read_text())["project"]
    assert "cobra==0.29.1" in project["optional-dependencies"]["metabolic"]
    assert all("cobra" not in item for item in project["dependencies"])
    assert "R 4.4.3" in (extracted / "INSTALL.md").read_text()


def test_binary_resources_preserve_every_byte(packager, collection):
    content = b"\x89PNG\r\n\x1a\n\x00\xff\xfe\r\n"
    path = collection / ".agents/skills/first-skill/references/diagram.png"
    path.write_bytes(content)
    files = packager.package_files(collection)
    assert files[path.relative_to(collection).as_posix()] == content
    packager.validate_archive(packager.archive_bytes(files), files)


@pytest.mark.parametrize(
    "name",
    [
        "../escape",
        "/absolute",
        "C:/drive",
        "a\\b",
        "a//b",
        "a/./b",
        "a/../b",
        "CON.txt",
        "a/LPT1",
        "a/trailing.",
        "a/trailing ",
        "a/file:stream",
        "a/\x00bad",
        "a/.env",
        "a/credentials.json",
        "a/private.key",
    ],
)
def test_unsafe_and_credential_paths_rejected_before_extraction(packager, name):
    with pytest.raises(ValueError):
        packager.archive_bytes({name: b"data"})
    with pytest.raises(ValueError):
        packager.validate_archive(b"not yet a zip", {name: b"data"})


@pytest.mark.parametrize(
    "body",
    [b"-----BEGIN PRIVATE KEY-----", b"ghp_" + b"x" * 32, b"Authorization: Bearer " + b"x" * 32],
)
def test_credential_content_rejected_without_echoing_it(packager, collection, body):
    (collection / "src/bioskills/example.py").write_bytes(body)
    with pytest.raises(ValueError, match="Credential-like source content") as failure:
        packager.package_files(collection)
    assert body.decode() not in str(failure.value)


def test_case_collisions_rejected(packager, collection):
    with pytest.raises(ValueError, match="collide"):
        packager.archive_bytes({"a.md": b"one", "A.md": b"two"})
    if os.name == "nt":
        return  # The dictionary above exercises this policy on case-insensitive systems.
    path = collection / ".agents/skills/first-skill/references/METHODS.md"
    path.write_text("Conflicting path")
    with pytest.raises(ValueError, match="collide"):
        packager.package_files(collection)


def test_symlink_resources_rejected(packager, collection):
    link = collection / ".agents/skills/first-skill/references/linked.md"
    try:
        link.symlink_to(collection / "LICENSE")
    except OSError:
        pytest.skip("Symlink creation is unavailable for this test account")
    with pytest.raises(ValueError, match="Linked"):
        packager.package_files(collection)


@pytest.mark.parametrize("name", ["Bioinformatics-Agent-Skills-Toolkit.zip", "unreviewed.ZIP"])
def test_freshness_checks_exact_inventory_and_checksums(packager, collection, monkeypatch, name):
    monkeypatch.setattr(packager, "ROOT", collection)
    assert packager.main(["--tag", "v9.8.7"]) == 0
    output = collection / "dist/releases/v9.8.7"
    archives = {f"bioskills-{variant}-v9.8.7.zip" for variant in packager.VARIANTS}
    assert {p.name for p in output.glob("*.zip")} == archives
    lines = (output / "SHA256SUMS").read_text().splitlines()
    assert {line.split("  ")[1] for line in lines} == archives
    for line in lines:
        checksum, archive = line.split("  ")
        assert hashlib.sha256((output / archive).read_bytes()).hexdigest() == checksum
    release = json.loads((output / "RELEASE.json").read_bytes())
    assert release["version"] == "9.8.7" and release["clinical_validation"] is False
    assert {row["name"] for row in release["archives"]} == archives
    for row in release["archives"]:
        with zipfile.ZipFile(output / row["name"]) as zipped:
            assert row["files"] == len(zipped.namelist())
            assert row["skills"] == sum(name.endswith("/SKILL.md") for name in zipped.namelist())
    assert packager.main(["--check"]) == 0
    (output / name).write_bytes(b"unwanted")
    for arguments in (["--check"], ["--tag", "v0.0.1"]):
        with pytest.raises(SystemExit) as failure:
            packager.main(arguments)
        assert failure.value.code == 1


def test_reject_reference_that_escapes_skill_even_when_bundled(packager, collection):
    skill = collection / ".agents/skills/first-skill/SKILL.md"
    with skill.open("a") as stream:
        stream.write("[dependency](../second-skill/SKILL.md)\n")
    with pytest.raises(ValueError, match="reference leaves the individual skill"):
        packager.package_files(collection)


def test_documented_missing_executable_rejected(packager, collection):
    with (collection / "INSTALL.md").open("a") as stream:
        stream.write("Run `python examples/not-bundled.py`.\n")
    with pytest.raises(ValueError, match="Unbundled executable"):
        packager.package_files(collection)


@pytest.mark.parametrize(
    "name", ["src/bioskills/validators.py", "recipes/rnaseq/install.R", "examples/expanded/run.py"]
)
def test_missing_required_runtime_resource_rejected(packager, collection, name):
    (collection / name).unlink()
    with pytest.raises(ValueError, match="Missing required executable"):
        packager.package_files(collection)


@pytest.mark.parametrize(
    "name",
    [
        "examples/hidden.exe",
        "examples/nested.zip",
        "src/bioskills/.env",
        "recipes/rnaseq/credentials.json",
    ],
)
def test_unexpected_toolkit_resources_rejected(packager, collection, name):
    (collection / name).write_text("Unreviewed content")
    with pytest.raises(ValueError, match="Unexpected toolkit|Credential-like"):
        packager.package_files(collection)
