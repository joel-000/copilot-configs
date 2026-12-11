from pathlib import Path

import pytest

from scripts.validate import validate_pack_tree


def validate_pack(
    tmp_path: Path,
    skills_value: str,
    skill_name: str = "example-skill",
) -> list[str]:
    agents_dir = tmp_path / "agents"
    skill_dir = tmp_path / "skills" / "example-skill"
    agents_dir.mkdir()
    skill_dir.mkdir(parents=True)

    (skill_dir / "SKILL.md").write_text(
        f"---\nname: {skill_name}\ndescription: Example workflow\n---\n",
        encoding="utf-8",
    )
    (agents_dir / "reviewer.agent.md").write_text(
        "---\n"
        "name: Reviewer\n"
        "description: Example reviewer\n"
        f"{skills_value}\n"
        "---\n",
        encoding="utf-8",
    )

    errors: list[str] = []
    validate_pack_tree(
        tmp_path, errors, require_subdirs=False, check_prompt_artifacts=False
    )
    return errors


@pytest.mark.parametrize(
    "skills_value",
    [
        "skills: [example-skill]",
        "skills:\n  - example-skill",
        "skills: ['example-skill']",
        'skills:\n  - "example-skill"',
    ],
)
def test_accepts_existing_skill_references(tmp_path: Path, skills_value: str) -> None:
    assert validate_pack(tmp_path, skills_value) == []


def test_accepts_indentationless_skill_reference(tmp_path: Path) -> None:
    assert validate_pack(tmp_path, "skills:\n- example-skill") == []


def test_checks_skill_references_after_blank_lines(tmp_path: Path) -> None:
    errors = validate_pack(
        tmp_path,
        "skills:\n  - example-skill\n\n  - missing-skill",
    )

    assert len(errors) == 1
    assert "unknown skill reference 'missing-skill'" in errors[0]


def test_rejects_scalar_in_block_skill_list(tmp_path: Path) -> None:
    errors = validate_pack(tmp_path, "skills:\n  missing-skill")

    assert len(errors) == 1
    assert "unparseable skills list" in errors[0]


def test_rejects_unknown_skill_reference(tmp_path: Path) -> None:
    errors = validate_pack(tmp_path, "skills: [missing-skill]")

    assert len(errors) == 1
    assert "unknown skill reference 'missing-skill'" in errors[0]


def test_rejects_unparseable_skill_list(tmp_path: Path) -> None:
    errors = validate_pack(tmp_path, "skills: example-skill")

    assert len(errors) == 1
    assert "unparseable skills list" in errors[0]


@pytest.mark.parametrize(
    "skills_value",
    [
        "skills: ['example-skill]",
        "skills: [example-skill']",
        "skills:\n  - 'example-skill",
        "skills:\n  - example-skill'",
        'skills: ["example-skill]',
        'skills: [example-skill"]',
        'skills:\n  - "example-skill',
        'skills:\n  - example-skill"',
    ],
)
def test_rejects_unmatched_skill_quotes(
    tmp_path: Path, skills_value: str
) -> None:
    errors = validate_pack(tmp_path, skills_value)

    assert len(errors) == 1
    assert "unparseable skills list" in errors[0]


def test_requires_skill_name_to_match_directory(tmp_path: Path) -> None:
    errors = validate_pack(
        tmp_path,
        "skills: [example-skill]",
        skill_name="different-skill",
    )

    assert len(errors) == 1
    assert "does not match directory 'example-skill'" in errors[0]
