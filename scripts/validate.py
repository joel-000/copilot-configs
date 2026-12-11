#!/usr/bin/env python3
"""Validate the Copilot configuration pack."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parent.parent
COPILOT_ROOT = ROOT / "copilot"
REQUIRED_SUBDIRS = ("agents", "instructions", "skills")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---", re.S)
KEY_RE = re.compile(r"^(\w[\w-]*):", re.M)
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ValidationError(Exception):
    """Raised when a configuration artifact cannot be validated."""


def parse_frontmatter(path: Path) -> Tuple[Set[str], str]:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValidationError(f"missing YAML frontmatter: {path}")
    frontmatter = match.group(1)
    keys = set(KEY_RE.findall(frontmatter))
    return keys, frontmatter


def extract_scalar(frontmatter: str, key: str) -> Optional[str]:
    match = re.search(rf"^{re.escape(key)}:\s*(.+)$", frontmatter, re.M)
    if not match:
        return None
    return match.group(1).strip().strip("\"'")


def extract_indented_block(frontmatter: str, key: str) -> Optional[str]:
    match = re.search(
        rf"^{re.escape(key)}:\s*\n((?:[ \t].*(?:\n|$))*)", frontmatter, re.M
    )
    if not match:
        return None
    return match.group(1)


def extract_handoff_agents(frontmatter: str) -> List[str]:
    block = extract_indented_block(frontmatter, "handoffs")
    if not block:
        return []
    return [
        value.strip().strip("\"'")
        for value in re.findall(r"^\s+agent:\s*(.+)$", block, re.M)
    ]


def extract_skill_references(frontmatter: str) -> Optional[List[str]]:
    lines = frontmatter.splitlines()
    skill_line = next(
        (index for index, line in enumerate(lines) if line.startswith("skills:")),
        None,
    )
    if skill_line is None:
        return []

    match = re.fullmatch(r"skills:[ \t]*(.*)", lines[skill_line])
    if not match:
        return None

    value = match.group(1).strip()
    if value.startswith("[") and value.endswith("]"):
        entries = value[1:-1].strip()
        if not entries:
            return []
        values = [entry.strip() for entry in entries.split(",")]
    elif not value:
        values = []
        for line in lines[skill_line + 1 :]:
            if KEY_RE.match(line):
                break
            item = re.fullmatch(r"[ \t]*-[ \t]+(.+?)\s*", line)
            if item:
                values.append(item.group(1))
            elif line.strip() and not line.lstrip().startswith("#"):
                return None
        if not values:
            return None
    else:
        return None

    references = []
    for value in values:
        reference = value.strip()
        if reference.startswith(("'", '"')) or reference.endswith(("'", '"')):
            if (
                len(reference) < 2
                or reference[0] != reference[-1]
                or reference[0] not in ("'", '"')
            ):
                return None
            reference = reference[1:-1]
        if not SKILL_ID_RE.fullmatch(reference):
            return None
        references.append(reference)
    return references


def count_yaml_list_items(block: Optional[str]) -> int:
    if not block:
        return 0
    return len(re.findall(r"^\s*-\s+", block, re.M))


def check_required_keys(
    path: Path, required_keys: Iterable[str], errors: List[str]
) -> Optional[Tuple[Set[str], str]]:
    try:
        keys, frontmatter = parse_frontmatter(path)
    except ValidationError as exc:
        errors.append(str(exc))
        return None

    missing = [key for key in required_keys if key not in keys]
    if missing:
        errors.append(f"missing {', '.join(missing)} in {path}")
    return keys, frontmatter


def check_for_symlinks(base_dir: Path, errors: List[str]) -> None:
    for path in sorted(base_dir.rglob("*")):
        if path.is_symlink():
            errors.append(f"symlink artifacts are not allowed: {path}")


def collect_agent_records(
    agents_dir: Path, errors: List[str]
) -> Tuple[Dict[str, Path], Dict[str, Path], List[Tuple[Path, Set[str], str]]]:
    agent_names: Dict[str, Path] = {}
    agent_ids: Dict[str, Path] = {}
    agent_records: List[Tuple[Path, Set[str], str]] = []

    if not agents_dir.is_dir():
        return agent_names, agent_ids, agent_records

    for path in sorted(agents_dir.glob("*.agent.md")):
        result = check_required_keys(path, ("name", "description"), errors)
        if not result:
            continue
        keys, frontmatter = result
        name = extract_scalar(frontmatter, "name")
        if not name:
            errors.append(f"missing parseable name in {path}")
            continue
        if name in agent_names:
            errors.append(
                f"duplicate agent name {name!r} in {path} and {agent_names[name]}"
            )
            continue
        agent_names[name] = path
        agent_ids[path.name[: -len(".agent.md")]] = path
        agent_records.append((path, keys, frontmatter))

    return agent_names, agent_ids, agent_records


def validate_agent_handoffs(
    agent_names: Dict[str, Path],
    agent_ids: Dict[str, Path],
    agent_records: List[Tuple[Path, Set[str], str]],
    errors: List[str],
) -> None:
    for path, keys, frontmatter in agent_records:
        if "handoffs" not in keys:
            continue
        handoff_block = extract_indented_block(frontmatter, "handoffs")
        handoff_agents = extract_handoff_agents(frontmatter)
        if count_yaml_list_items(handoff_block) > len(handoff_agents):
            errors.append(f"missing parseable handoff agent reference in {path}")
        for agent in handoff_agents:
            if agent not in agent_names and agent not in agent_ids:
                errors.append(f"unknown handoff agent {agent!r} in {path}")


def validate_agent_skills(
    agent_records: List[Tuple[Path, Set[str], str]],
    skills_dir: Path,
    errors: List[str],
) -> None:
    available_skills = {
        path.parent.name for path in skills_dir.glob("*/SKILL.md")
    }
    for path, keys, frontmatter in agent_records:
        if "skills" not in keys:
            continue
        references = extract_skill_references(frontmatter)
        if references is None:
            errors.append(f"unparseable skills list in {path}")
            continue
        for skill in references:
            if skill not in available_skills:
                errors.append(f"unknown skill reference {skill!r} in {path}")


def validate_instructions_dir(instructions_dir: Path, errors: List[str]) -> None:
    if not instructions_dir.is_dir():
        return

    for path in sorted(instructions_dir.glob("*.instructions.md")):
        check_required_keys(path, ("description", "applyTo"), errors)


def validate_skills_dir(skills_dir: Path, errors: List[str]) -> None:
    if not skills_dir.is_dir():
        return

    for path in sorted(skills_dir.glob("*/SKILL.md")):
        result = check_required_keys(path, ("name", "description"), errors)
        if not result:
            continue
        _, frontmatter = result
        name = extract_scalar(frontmatter, "name")
        if not name:
            errors.append(f"missing parseable name in {path}")
        elif name != path.parent.name:
            errors.append(
                f"skill name {name!r} does not match directory "
                f"{path.parent.name!r} in {path}"
            )


def check_for_prompt_artifacts(base_dir: Path, errors: List[str]) -> None:
    for path in sorted(base_dir.rglob("*.prompt.md")):
        errors.append(f"legacy prompt artifacts are not allowed: {path}")


def validate_pack_tree(
    pack_root: Path, errors: List[str], require_subdirs: bool, check_prompt_artifacts: bool
) -> None:
    if not pack_root.is_dir():
        if require_subdirs:
            errors.append(f"missing source directory: {pack_root}")
        return

    if require_subdirs:
        for name in REQUIRED_SUBDIRS:
            subdir = pack_root / name
            if not subdir.is_dir():
                errors.append(f"missing expected directory: {subdir}")
        check_for_symlinks(pack_root, errors)
        if check_prompt_artifacts:
            check_for_prompt_artifacts(pack_root, errors)

    agent_names, agent_ids, agent_records = collect_agent_records(pack_root / "agents", errors)
    validate_agent_handoffs(agent_names, agent_ids, agent_records, errors)
    validate_agent_skills(agent_records, pack_root / "skills", errors)
    validate_instructions_dir(pack_root / "instructions", errors)
    validate_skills_dir(pack_root / "skills", errors)


def main() -> int:
    errors: List[str] = []

    instructions_path = COPILOT_ROOT / "copilot-instructions.md"
    if not instructions_path.is_file():
        errors.append(f"missing global instructions: {instructions_path}")
    else:
        word_count = len(instructions_path.read_text(encoding="utf-8").split())
        if word_count > 550:
            errors.append(
                f"global instructions contain {word_count} words; maximum is 550: "
                f"{instructions_path}"
            )

    validate_pack_tree(
        COPILOT_ROOT, errors, require_subdirs=True, check_prompt_artifacts=True
    )
    validate_pack_tree(
        ROOT / ".github", errors, require_subdirs=False, check_prompt_artifacts=False
    )

    if errors:
        print("Validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
