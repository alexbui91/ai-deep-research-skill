"""Tests for Markdown -> PDF conversion via Chrome Headless (clickable TOC, bookmarks, math, images)."""

from __future__ import annotations

import sys
from pathlib import Path

import pymupdf
from PIL import Image

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from md_to_pdf_chrome import convert_markdown_to_pdf_chrome  # noqa: E402

SAMPLE_MD = r"""---
title: "Clickable TOC & Math Test Report (2024–2026)"
mode: "literature-review"
depth: "medium"
date: "2026-12-20"
language: "en"
---

# Clickable TOC & Math Test Report (2024–2026)

## Executive Summary

Testing clickable Table of Contents links, ASCII slugs with math ($\pi_0$), and local image staging.

## Table of Contents

- **Chapter 1. Methods**
  - 1.1 Flow Policies ($\pi_0$)
- **Chapter 2. Results**

## Chapter 1. Methods

### 1.1 Flow Policies ($\pi_0$)

A test equation: $\mathcal{L}_{flow} = \|v_\theta(a_\tau, \tau) - (a_1 - a_0)\|_2^2$.

![Sample diagram](assets/sample.png)

*Figure 1. Synthetic test image for staging check.*

## Chapter 2. Results

Cost note: \$100 and $25M stay plain text.
"""


def test_md_to_pdf_chrome_clickable_toc_and_bookmarks(tmp_path: Path) -> None:
    assets_dir = tmp_path / "assets"
    assets_dir.mkdir()
    Image.new("RGB", (320, 180), (30, 64, 175)).save(assets_dir / "sample.png", "PNG")

    md_file = tmp_path / "report.md"
    pdf_file = tmp_path / "report.pdf"
    md_file.write_text(SAMPLE_MD, encoding="utf-8")

    stats = convert_markdown_to_pdf_chrome(md_file, pdf_file, toc_page_break=True)
    assert pdf_file.exists() and pdf_file.stat().st_size > 10_000
    assert stats["bookmarks"] == 4
    assert stats["images"] >= 1

    doc = pymupdf.open(pdf_file)
    try:
        toc = doc.get_toc()
        assert len(toc) == 4
        assert any("1.1 Flow Policies" in row[1] for row in toc)

        p2_links = [lnk for lnk in doc[1].get_links() if lnk.get("kind") == pymupdf.LINK_NAMED]
        assert len(p2_links) == 4
        assert "--" not in doc[1].get_text()

        full_text = "\n".join(page.get_text("text") for page in doc)
        assert "MATHPLACEHOLDER" not in full_text
    finally:
        doc.close()
