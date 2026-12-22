"""Tests for Markdown -> PDF conversion via XeLaTeX (EN/VI + math + tables)."""

from __future__ import annotations

import sys
from pathlib import Path

import pymupdf

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from md_to_pdf import convert_markdown_to_pdf  # noqa: E402

SAMPLE_VI_MD = r"""---
title: "Tổng hợp cơ chế chú ý và nén KV-cache (2024–2026)"
language: "vi"
---

# Tổng hợp cơ chế chú ý và nén KV-cache (2024–2026)

> **Lưu ý:** Báo cáo kiểm thử tiếng Việt có dấu, bảng biểu và công thức toán học, chi phí $10M and $25M.

## Tóm tắt điều hành

Mức suy giảm độ chính xác nằm trong khoảng cho phép theo [ICLR 2025 Paper](https://openreview.net/forum?id=example) với hàm mất mát $\mathcal{L}_{total} = \alpha \sum_{i=1}^N \|x_i - \hat{x}_i\|_2^2$.

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

## Bảng so sánh

| Phương pháp | Hội nghị | Chi phí bộ nhớ | Độ chính xác |
| :--- | :--- | :--- | :--- |
| StreamingLLM | ICLR 2024 | 14 GB VRAM | 91.2% |
| PyramidKV | NeurIPS 2024 | 11 GB VRAM | 93.4% |
"""


def test_md_to_pdf_vietnamese_and_math(tmp_path: Path) -> None:
    md_file = tmp_path / "sample_vi.md"
    pdf_file = tmp_path / "sample_vi.pdf"
    md_file.write_text(SAMPLE_VI_MD, encoding="utf-8")

    convert_markdown_to_pdf(md_file, pdf_file, keep_tex=True)
    assert pdf_file.exists() and pdf_file.stat().st_size > 10_000
    assert pdf_file.with_suffix(".tex").exists()

    doc = pymupdf.open(pdf_file)
    assert doc.page_count >= 1
    extracted = "\n".join(page.get_text("text") for page in doc)
    assert "Tóm tắt điều hành" in extracted
    assert "Bảng so sánh" in extracted
    assert "$10M and $25M" in extracted
    assert "PyramidKV" in extracted
