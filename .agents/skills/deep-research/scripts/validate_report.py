#!/usr/bin/env python3
"""Validate generated Deep Research Markdown reports for rigor, templates, and style."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

SKILL_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = SKILL_DIR / "templates" / "manifest.yaml"

PLACEHOLDER_PATTERNS = [
    re.compile(r"\b_TBD_\b", re.IGNORECASE),
    re.compile(r"_Pending research\._", re.IGNORECASE),
    re.compile(r"\[INSERT\s+[^\]]+\]"),
    re.compile(r"<!--.*?-->", re.DOTALL),
]

NUMERIC_CLAIM_RE = re.compile(r"(?:\b\d+(?:\.\d+)?%|\b\d+(?:\.\d+)?\s*(?:GB|VRAM|FLOPs|Hz|ms|fps|AP\d+|F1)\b)")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(https?://[^)\s]+\)")
VI_HEADING_FORBIDDEN_RE = re.compile(r"\bTừ\s+.+\s+đến\b", re.IGNORECASE)
VI_TRUNCATED_VERB_RE = re.compile(r"^#{1,4}\s+(?:Cài|Xoá|Xóa|So|Sửa|Thêm|Thử|Chép|Gỡ|Tìm|Đổi|Kiểm|Suy)\b")


def strip_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            meta = yaml.safe_load(text[4:end]) or {}
            return (meta if isinstance(meta, dict) else {}), text[end + 5 :]
    return {}, text


def extract_h2_headings(body: str) -> list[str]:
    in_code = False
    headings: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if not in_code and stripped.startswith("## "):
            headings.append(stripped[3:].strip())
    return headings


def check_vietnamese_title_case(heading: str) -> bool:
    """Flag obvious English-style Title Case across multi-word Vietnamese headings."""
    words = [w.strip(".,:;!?()[]{}\"'") for w in heading.split()]
    vi_stop_words = {"và", "của", "trong", "cho", "về", "với", "các", "những", "qua", "theo", "tại", "khi", "đến", "giữa"}
    caps = 0
    checked = 0
    for idx, w in enumerate(words):
        if idx == 0 or not w or w.isupper() or any(ch.isdigit() for ch in w):
            continue
        if w.lower() in vi_stop_words:
            checked += 1
            if w[0].isupper():
                caps += 1
        elif any(ord(ch) > 127 for ch in w):
            checked += 1
            if w[0].isupper():
                caps += 1
    return checked >= 3 and caps >= max(2, checked // 2 + 1)


def validate_report(
    report_path: Path,
    template_id: str | None = None,
    lang: str | None = None,
    strict_citations: bool = True,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    raw = report_path.read_text(encoding="utf-8")
    meta, body = strip_frontmatter(raw)
    effective_lang = lang or str(meta.get("language") or "").lower() or "en"

    # 1. Placeholders
    for pat in PLACEHOLDER_PATTERNS:
        m = pat.search(raw)
        if m:
            errors.append(f"Unresolved template placeholder or HTML comment found: {m.group(0)[:60]!r}")

    # 2. Required template headings
    if template_id and MANIFEST_PATH.exists():
        manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8")) or {}
        tpl = (manifest.get("templates") or {}).get(template_id)
        if not tpl:
            errors.append(f"Unknown template_id {template_id!r} in {MANIFEST_PATH}")
        else:
            h2s = extract_h2_headings(body)
            h2_lower = {h.lower() for h in h2s}
            for req in tpl.get("required_headings", []):
                if req.lower() not in h2_lower:
                    errors.append(f"Missing required H2 section for {template_id}: {req!r}")

    # 3. Citation coverage check on numeric/benchmark claims
    in_code = False
    uncited_lines: list[int] = []
    for lineno, line in enumerate(body.splitlines(), 1):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s or s.startswith("#") or s.startswith("---"):
            continue
        if NUMERIC_CLAIM_RE.search(s) and not MARKDOWN_LINK_RE.search(s):
            uncited_lines.append(lineno)

    if uncited_lines:
        msg = (
            f"{len(uncited_lines)} line(s) contain numeric/benchmark metrics without an inline "
            f"HTTP/HTTPS citation link (lines: {uncited_lines[:8]})"
        )
        if strict_citations and len(uncited_lines) > 3:
            errors.append(msg)
        else:
            warnings.append(msg)

    # 4. Vietnamese style checks
    if effective_lang == "vi":
        for lineno, line in enumerate(body.splitlines(), 1):
            s = line.strip()
            if s.startswith("#"):
                h_text = s.lstrip("#").strip()
                if VI_HEADING_FORBIDDEN_RE.search(h_text):
                    errors.append(f"Line {lineno}: Vietnamese heading uses 'Từ ... đến ...' ({h_text!r}); use 'Liên hệ giữa ... và ...' or scope phrasing.")
                if VI_TRUNCATED_VERB_RE.match(s):
                    warnings.append(f"Line {lineno}: Possible truncated verb in heading ({h_text!r}).")
                if check_vietnamese_title_case(h_text):
                    warnings.append(f"Line {lineno}: Possible English-style Title Case in Vietnamese heading ({h_text!r}).")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a generated Deep Research Markdown report.")
    parser.add_argument("report", type=Path, help="Path to Markdown report")
    parser.add_argument("--template-id", help="Template ID from templates/manifest.yaml")
    parser.add_argument("--lang", choices=("en", "vi"), help="Override language from frontmatter")
    parser.add_argument("--no-strict-citations", action="store_true", help="Downgrade uncited numeric lines to warnings")
    args = parser.parse_args()

    if not args.report.exists():
        print(f"Report not found: {args.report}", file=sys.stderr)
        return 2

    errors, warnings = validate_report(
        args.report,
        template_id=args.template_id,
        lang=args.lang,
        strict_citations=not args.no_strict_citations,
    )
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")

    if errors:
        print(f"Validation FAILED ({len(errors)} error(s), {len(warnings)} warning(s)).")
        return 1
    print(f"Validation PASSED ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
