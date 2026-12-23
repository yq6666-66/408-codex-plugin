#!/usr/bin/env python3
"""Single source of truth for the release payload: allowlist, schemas of record, and ZIP validation.

This module must stay importable with the Python standard library only, so that
consumer-side fixed-version install verification works without PyYAML/jsonschema.
"""

from __future__ import annotations

import stat
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipInfo


PLUGIN_RELATIVE_PATH = PurePosixPath("plugins/kaoyan-408")

PUBLISHED_29_SKILLS = {
    "408-error-diagnosis",
    "408-concept-followup",
    "408-calculation-check",
    "kaoyan-408-planner",
    "kaoyan-review-executor",
    "kaoyan-progress-diagnostician",
    "kaoyan-error-loop-coach",
    "kaoyan-mock-exam-coach",
    "kaoyan-408-tutor",
    "kaoyan-math-coach",
    "kaoyan-english-coach",
    "kaoyan-politics-coach",
    "kaoyan-past-paper-searcher",
    "kaoyan-past-paper-analyst",
    "kaoyan-material-study-assistant",
    "kaoyan-official-info-researcher",
    "kaoyan-admissions-researcher",
}

RETIRED_SKILL_IDS = {
    "408-error-diagnosis", "408-concept-followup", "408-calculation-check",
    "kaoyan-408-planner", "kaoyan-review-executor", "kaoyan-progress-diagnostician",
    "kaoyan-past-paper-searcher", "kaoyan-past-paper-analyst",
}
RC1_SKILLS = (PUBLISHED_29_SKILLS - RETIRED_SKILL_IDS) | {
    "kaoyan-study-cycle", "kaoyan-past-paper", "kaoyan-variant-lab",
    "kaoyan-written-answer-rubric", "kaoyan-mastery-map", "kaoyan-syllabus-diff",
}
EXPECTED_SKILLS = RC1_SKILLS | {"kaoyan-time-sensitive"}
RC1_RESOURCES = {
    "modes/tutor-explain.md", "modes/tutor-first-error.md",
    "modes/tutor-concept.md", "modes/tutor-calculation.md",
    "modes/study-plan.md", "modes/study-session.md", "modes/study-diagnose.md",
    "modes/paper-discover.md", "modes/paper-analyze.md",
    "study-materials/entries.json", "study-materials/questions.json", "study-materials/sources.json",
}
CANDIDATE_RESOURCES = RC1_RESOURCES | {"time-sensitive-response-contract.md", "modes/rule-switch.md", "rule-switch/questions.json", "rule-switch/answers.json"}
CANDIDATE_RUNTIME_SCRIPTS = {
    "visual_demos.py",
}
EXPECTED_VISUALIZERS = {
    "ds-mst.html",
    "ds-aov-aoe.html",
    "ds-dijkstra.html",
    "ds-trees.html",
    "ds-bplus-tree.html",
    "ds-hash-collision.html",
    "ds-hash-asl.html",
    "ds-sort-insertion.html",
    "ds-sort-exchange.html",
    "ds-sort-selection.html",
    "ds-sort-merge.html",
    "ds-sort-radix.html",
    "ds-sort-external.html",
    "co-ieee754.html",
    "co-cache-mapping.html",
    "co-pipeline.html",
    "os-cpu-scheduling.html",
    "os-banker.html",
    "os-page-replacement.html",
    "os-disk-scheduling.html",
    "cn-subnet-cidr.html",
    "cn-tcp-handshake.html",
    "cn-tcp-congestion.html",
    "math-calculus-extrema.html",
    "math-double-integral.html",
    "math-linear-transform.html",
    "math-prob-normal.html",
    "math-3d-surfaces.html",
    "math-3d-triple-integral.html",
    "math-3d-vector-space.html",
    "en-long-sentence.html",
    "en-reading-logic.html",
    "pol-timeline-history.html",
    "pol-marx-framework.html",
}

EXPECTED_REFERENCES = {
    "rule-cards.json",
    "knowledge-point-basis.md",
    "calculation-conventions.md",
    "kp-408.json",
    "kp-408.schema.json",
    "knowledge-point-basis-contract.md",
    "admissions-research-contract.md",
    "capability-routing-contract.md",
    "evidence-copyright-contract.md",
    "learning-layer-contract.md",
    "obsidian-brain-contract.md",
    "notion-brain-contract.md",
    "portable-learning-records.md",
    "portable-learning-records.schema.json",
    "past-paper-source-contract.md",
    "past-paper-knowledge.schema.json",
    "beginner-visual-answer-contract.md",
}

KNOWLEDGE_CARD_IDS = ('CN-APP-001', 'CN-ARCH-001', 'CN-ARQ-001', 'CN-LAN-001', 'CN-LINK-001', 'CN-MAC-001', 'CN-NET-001', 'CN-NET-002', 'CN-NET-003', 'CN-PERF-001', 'CN-PHY-001', 'CN-ROUTE-001', 'CN-TCP-001', 'CN-TCP-002', 'CN-TRANS-001', 'CO-ALU-001', 'CO-BUS-001', 'CO-CACHE-001', 'CO-CACHE-002', 'CO-CPU-001', 'CO-CPU-002', 'CO-DATA-001', 'CO-DATA-002', 'CO-IO-001', 'CO-IO-002', 'CO-IO-003', 'CO-ISA-001', 'CO-MEM-001', 'CO-PERF-001', 'CO-PIPE-001', 'DS-ALG-001', 'DS-ARRAY-001', 'DS-GRAPH-001', 'DS-GRAPH-002', 'DS-GRAPH-003', 'DS-GRAPH-004', 'DS-LIST-001', 'DS-QUEUE-001', 'DS-SEARCH-001', 'DS-SEARCH-002', 'DS-SEARCH-003', 'DS-SORT-001', 'DS-STACK-001', 'DS-TREE-001', 'DS-TREE-002', 'OS-BASIC-001', 'OS-DEAD-001', 'OS-DISK-001', 'OS-FILE-001', 'OS-MEM-001', 'OS-MEM-002', 'OS-MEM-003', 'OS-MEM-004', 'OS-MEM-005', 'OS-PROC-001', 'OS-PROC-002', 'OS-SCHED-001', 'OS-SCHED-002', 'OS-SYNC-001', 'OS-SYNC-002')

EXPECTED_RUNTIME_SCRIPTS = {
    "knowledge_cards.py",
    "configure_obsidian_brain.py",
    "health_check.py",
    "records.py",
    "study_simulator.py",
}

ALLOWED_PLUGIN_ROOTS = {".codex-plugin", ".zcode-plugin", ".codebuddy-plugin", ".claude-plugin", "skills", "references", "assets", "scripts"}
CODEX_MANIFEST_RELATIVE = ".codex-plugin/plugin.json"
ZCODE_MANIFEST_RELATIVE = ".zcode-plugin/plugin.json"
CODEBUDDY_MANIFEST_RELATIVE = ".codebuddy-plugin/plugin.json"
CLAUDE_MANIFEST_RELATIVE = ".claude-plugin/plugin.json"
SEMVER_PATTERN = r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$"
PLACEHOLDER = "TO" + "DO"

FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)
UTF8_FLAG = 0x800


class ValidationError(RuntimeError):
    """Raised when a repository or release contract is violated."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def read_utf8_text(path: Path, *, require_lf: bool = True) -> str:
    try:
        payload = path.read_bytes()
    except OSError as exc:
        raise ValidationError(f"cannot read {path}: {exc}") from exc
    require(b"\x00" not in payload, f"text file contains NUL bytes: {path}")
    if require_lf:
        require(b"\r" not in payload, f"release text must use LF, not CRLF: {path}")
    try:
        return payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationError(f"file is not valid UTF-8: {path}: {exc}") from exc


def expected_release_files(
    skills=EXPECTED_SKILLS,
    extra_references=CANDIDATE_RESOURCES,
    extra_scripts=CANDIDATE_RUNTIME_SCRIPTS,
    extra_visualizers=EXPECTED_VISUALIZERS,
) -> frozenset[str]:
    names = {
        CODEX_MANIFEST_RELATIVE,
        ZCODE_MANIFEST_RELATIVE,
        CODEBUDDY_MANIFEST_RELATIVE,
        CLAUDE_MANIFEST_RELATIVE,
        "assets/kaoyan-408.svg",
        *(f"assets/visualizers/{name}" for name in extra_visualizers),
        *(f"references/{name}" for name in EXPECTED_REFERENCES | extra_references),
        *(f"references/knowledge-cards/{point_id}.json" for point_id in KNOWLEDGE_CARD_IDS),
        *(f"scripts/{name}" for name in EXPECTED_RUNTIME_SCRIPTS | extra_scripts),
    }
    for skill in skills:
        names.add(f"skills/{skill}/SKILL.md")
        names.add(f"skills/{skill}/agents/openai.yaml")
    return frozenset(names)


ALLOWED_RELEASE_FILES = expected_release_files()
RC1_RELEASE_FILES = expected_release_files(RC1_SKILLS, RC1_RESOURCES, set(), set())
LEGACY_29_RELEASE_FILES = expected_release_files(PUBLISHED_29_SKILLS, set(), set(), set())
LEGACY_28_RELEASE_FILES = frozenset(
    name for name in LEGACY_29_RELEASE_FILES
    if not name.startswith("references/knowledge-cards/") and name != "scripts/knowledge_cards.py"
)


def release_files_for_version(version: str) -> frozenset[str]:
    """The published 2.8 family retains its original 60-file layout."""
    if version.startswith("2.8."):
        return LEGACY_28_RELEASE_FILES
    if version.startswith("2.9."):
        return LEGACY_29_RELEASE_FILES
    if version == "3.0.0-rc.1":
        return RC1_RELEASE_FILES
    return ALLOWED_RELEASE_FILES


class Utf8ZipInfo(ZipInfo):
    """ZipInfo that always marks names as UTF-8, including ASCII-only names."""

    def _encodeFilenameFlags(self) -> tuple[bytes, int]:  # noqa: N802 - zipfile API name
        return self.filename.encode("utf-8"), self.flag_bits | UTF8_FLAG


def plugin_tree_digest(payloads: dict[str, bytes]) -> str:
    """Hash a plugin tree unambiguously by path and payload length."""
    import hashlib

    digest = hashlib.sha256()
    for name in sorted(payloads):
        encoded_name = name.encode("utf-8")
        payload = payloads[name]
        digest.update(len(encoded_name).to_bytes(4, "big"))
        digest.update(encoded_name)
        digest.update(len(payload).to_bytes(8, "big"))
        digest.update(payload)
    return digest.hexdigest()


def validate_release_archive(archive_path: Path) -> tuple[str, ...]:
    """Reject malformed, ambiguous, or non-reproducible release ZIPs."""
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            duplicates = [name for name, count in Counter(names).items() if count > 1]
            if duplicates:
                raise ValidationError(f"release ZIP contains duplicate members: {sorted(duplicates)}")
            try:
                import json
                import re
                manifest = json.loads(archive.read(CODEX_MANIFEST_RELATIVE).decode("utf-8"))
                version = manifest["version"]
                if not isinstance(version, str) or re.fullmatch(SEMVER_PATTERN, version) is None:
                    raise ValueError("version must be release semver")
            except (KeyError, TypeError, ValueError, UnicodeError) as exc:
                raise ValidationError(f"release ZIP manifest is unreadable: {exc}") from exc
            allowed = release_files_for_version(version)
            if set(names) != set(allowed) or names != sorted(allowed):
                raise ValidationError("release ZIP does not match the exact ordered allowlist")
            if archive.comment:
                raise ValidationError("release ZIP comment must be empty")
            for info in infos:
                name = info.filename
                pure = PurePosixPath(name)
                if (
                    not name
                    or "\\" in name
                    or pure.is_absolute()
                    or any(part in {"", ".", ".."} for part in pure.parts)
                    or pure.as_posix() != name
                ):
                    raise ValidationError(f"unsafe or non-canonical ZIP path: {name}")
                mode = (info.external_attr >> 16) & 0xFFFF
                if info.create_system != 3 or not stat.S_ISREG(mode) or stat.S_IMODE(mode) != 0o644:
                    raise ValidationError(f"ZIP member metadata is not canonical regular 0644: {name}")
                if info.date_time != FIXED_ZIP_TIME:
                    raise ValidationError(f"ZIP member timestamp is not canonical: {name}")
                if info.compress_type != zipfile.ZIP_STORED:
                    raise ValidationError(f"ZIP member must use ZIP_STORED: {name}")
                if not (info.flag_bits & UTF8_FLAG):
                    raise ValidationError(f"ZIP member is missing the UTF-8 flag: {name}")
                payload = archive.read(info)
                if b"\x00" in payload or b"\r" in payload:
                    raise ValidationError(f"ZIP member is not canonical UTF-8/LF text: {name}")
                try:
                    payload.decode("utf-8")
                except UnicodeDecodeError as exc:
                    raise ValidationError(f"ZIP member is not valid UTF-8: {name}") from exc
            bad_member = archive.testzip()
            if bad_member is not None:
                raise ValidationError(f"ZIP CRC check failed: {bad_member}")
    except (OSError, zipfile.BadZipFile) as exc:
        raise ValidationError(f"invalid release ZIP: {archive_path}: {exc}") from exc
    return tuple(names)


def archive_manifest_version(archive_path: Path) -> str:
    """Read the manifest version from a release ZIP without trusting the filename."""
    import json
    import re

    with zipfile.ZipFile(archive_path, "r") as archive:
        payload = archive.read(".codex-plugin/plugin.json")
    try:
        manifest = json.loads(payload.decode("utf-8"))
        version = manifest["version"]
    except (KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ValidationError(f"release ZIP manifest is unreadable: {exc}") from exc
    if not isinstance(version, str) or re.fullmatch(
        r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version
    ) is None:
        raise ValidationError("release ZIP manifest version is not release semver")
    return version


def check_accuracy_semantics(record: dict) -> None:
    """Enforce numeric relationships JSON Schema cannot express portably."""
    import math

    require(record.get("recordType") == "ProgressSnapshot", "accuracy semantics require ProgressSnapshot")
    accuracy = record.get("accuracy")
    require(isinstance(accuracy, list), "ProgressSnapshot accuracy must be an array")
    for index, entry in enumerate(accuracy):
        require(isinstance(entry, dict), f"accuracy[{index}] must be an object")
        correct = entry.get("correct")
        total = entry.get("total")
        rate = entry.get("rate")
        if correct is not None and total is not None:
            require(correct <= total, f"accuracy[{index}].correct must not exceed total")
        if total == 0:
            require(correct in {None, 0}, f"accuracy[{index}].correct must be 0 or null when total is zero")
            require(rate is None, f"accuracy[{index}].rate must be null when total is zero")
        elif correct is not None and total is not None and rate is not None:
            expected_rate = correct / total
            require(
                math.isclose(rate, expected_rate, rel_tol=0.0, abs_tol=1e-12),
                f"accuracy[{index}].rate must equal correct / total",
            )


MASTERY_CAPABLE_EVIDENCE_TYPES = {"independent", "transfer"}


def retest_evidence_supports_mastery(item: dict) -> bool:
    """True only when structured retest evidence contains independent or transfer success."""
    evidence = item.get("retestEvidence")
    if not isinstance(evidence, list):
        return bool(item.get("masteryEvidence"))
    for entry in evidence:
        if not isinstance(entry, dict):
            continue
        if entry.get("evidenceType") in MASTERY_CAPABLE_EVIDENCE_TYPES and entry.get(
            "outcome"
        ) in {"correct", None}:
            return True
    return False


def check_mastery_evidence_semantics(record: dict) -> list[str]:
    """Return warnings when a mastered ReviewQueue item lacks qualifying evidence.

    Reading legacy records never fails on this rule; writing new 1.2 records must
    not upgrade an item to ``mastered`` without independent or transfer evidence.
    """
    warnings: list[str] = []
    if record.get("recordType") != "ReviewQueue":
        return warnings
    items = record.get("items")
    if not isinstance(items, list):
        return warnings
    for index, item in enumerate(items):
        if not isinstance(item, dict) or item.get("status") != "mastered":
            continue
        if retest_evidence_supports_mastery(item):
            continue
        warnings.append(
            f"items[{index}] is marked mastered without independent or transfer retest evidence"
        )
    return warnings
