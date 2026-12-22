"""Validate skill structure, progressive disclosure links, templates manifest, and report validator."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from validate_report import validate_report  # noqa: E402


def test_skill_md_concise_and_links_resolve() -> None:
    skill_md = SKILL_DIR / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    assert len(text.splitlines()) <= 200, "SKILL.md should stay concise for progressive disclosure"

    rel_links = re.findall(r"\]\((\./[^)]+)\)", text)
    assert rel_links, "Expected relative links in SKILL.md"
    for rel in rel_links:
        target = (SKILL_DIR / rel).resolve()
        assert target.exists(), f"Broken link in SKILL.md: {rel} -> {target}"


def test_manifest_templates_exist_and_have_required_headings() -> None:
    manifest_path = SKILL_DIR / "templates" / "manifest.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    templates = manifest.get("templates") or {}
    assert len(templates) >= 8

    for tpl_id, cfg in templates.items():
        tpl_file = SKILL_DIR / "templates" / cfg["path"]
        assert tpl_file.exists(), f"Missing template {tpl_id}: {tpl_file}"
        content = tpl_file.read_text(encoding="utf-8")
        for req in cfg.get("required_headings", []):
            assert f"## {req}" in content, f"Template {tpl_id} missing '## {req}'"


def test_validate_report_catches_placeholders_and_vi_rules(tmp_path: Path) -> None:
    bad_vi = tmp_path / "bad_vi.md"
    bad_vi.write_text(
        "---\nlanguage: vi\n---\n\n# Báo cáo\n\n## Từ lý thuyết đến thực nghiệm\n\n_Pending research._\n",
        encoding="utf-8",
    )
    errors, _ = validate_report(bad_vi, lang="vi")
    assert any("placeholder" in e.lower() for e in errors)
    assert any("Từ ... đến" in e for e in errors)

    good_en = tmp_path / "good_en.md"
    good_en.write_text(
        "---\nlanguage: en\n---\n\n# Good Report\n\n"
        "## Executive Summary\nGain is 12.4% ([Smith et al., 2025](https://arxiv.org/abs/2501.00001)).\n"
        "## Core Technical Synthesis\nDetails.\n"
        "## Comparative Matrix\nTable.\n"
        "## Key Research Gaps & Next Steps\nGaps.\n"
        "## Annotated References\n1. Ref.\n",
        encoding="utf-8",
    )
    errors_ok, warnings_ok = validate_report(good_en, template_id="short-en")
    assert errors_ok == []
    assert warnings_ok == []
