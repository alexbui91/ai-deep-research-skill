"""Tests for Markdown -> Word (.docx) conversion with native OMML math formula objects."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

from lxml import etree

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from md_to_docx import MATH_NS, convert_markdown_to_docx  # noqa: E402

FIXTURE_MD = r"""---
title: "Nghiên cứu cơ chế chú ý và tối ưu hóa hàm mất mát"
mode: "literature-review"
depth: "short"
language: "vi"
---

# Nghiên cứu cơ chế chú ý và tối ưu hóa hàm mất mát

> **Ghi chú:** Kiểm thử chuyển đổi công thức toán học sang đối tượng OMML gốc trong Word, cùng chi phí giả định $10M and $25M.

## Tổng hợp kỹ thuật cốt lõi

Hàm mất mát tổng hợp được xác định theo biểu thức $\mathcal{L}_{total} = \alpha \sum_{i=1}^N \|x_i - \hat{x}_i\|_2^2 + \beta \int_0^T e^{-t}\,dt$. Tham khảo chi tiết tại [NeurIPS Paper](https://neurips.cc/example).

$$
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

Biểu thức tích phân không cận trên có dạng $\sum_{k} \nabla_\theta \ell_k$ và ký hiệu chuẩn $AP_{50:95}$.

## Bảng so sánh

| Phương pháp | Công thức chính | Chi phí |
| :--- | :--- | :--- |
| Baseline A | $y = W x + b$ | $10M and $25M |
| Attention B | $\frac{1}{\sqrt{d_k}}$ | 24 GB VRAM |
"""


def test_md_to_docx_native_omml_math(tmp_path: Path) -> None:
    md_file = tmp_path / "sample_vi_math.md"
    docx_file = tmp_path / "sample_vi_math.docx"
    md_file.write_text(FIXTURE_MD, encoding="utf-8")

    warnings = convert_markdown_to_docx(md_file, docx_file)
    assert warnings == [], f"Unexpected math conversion warnings: {warnings}"
    assert docx_file.exists() and docx_file.stat().st_size > 5000

    with zipfile.ZipFile(docx_file, "r") as zf:
        doc_xml = zf.read("word/document.xml")

    root = etree.fromstring(doc_xml)
    omaths = root.findall(f".//{{{MATH_NS}}}oMath")
    omath_paras = root.findall(f".//{{{MATH_NS}}}oMathPara")
    fracs = root.findall(f".//{{{MATH_NS}}}f")
    narys = root.findall(f".//{{{MATH_NS}}}nary")
    sup_hides = root.findall(f".//{{{MATH_NS}}}supHide")

    assert len(omaths) >= 6, f"Expected >= 6 native <m:oMath> elements, got {len(omaths)}"
    assert len(omath_paras) == 1, f"Expected 1 centered display <m:oMathPara>, got {len(omath_paras)}"
    assert len(fracs) >= 2, "Expected fraction XML <m:f> elements for \\frac"
    assert len(narys) >= 2, "Expected n-ary XML <m:nary> elements for \\sum and \\int"
    assert len(sup_hides) >= 1, "Expected <m:supHide> for upper-limitless \\sum_{k=1}^M? Wait: ^M has sup; check empty slots"

    # Verify currency pair was NOT turned into math and Vietnamese UTF-8 survived intact.
    all_text = "".join(root.itertext())
    assert "$10M and $25M" in all_text
    assert "Nghiên cứu cơ chế chú ý và tối ưu hóa hàm mất mát" in all_text

    # Verify XML schema element order inside <m:r>: <m:rPr> must precede <w:rPr>, which must precede <m:t>.
    w_ns = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    for m_run in root.findall(f".//{{{MATH_NS}}}r"):
        tags = [c.tag for c in m_run]
        if f"{{{MATH_NS}}}rPr" in tags and f"{{{w_ns}}}rPr" in tags:
            assert tags.index(f"{{{MATH_NS}}}rPr") < tags.index(f"{{{w_ns}}}rPr")
        if f"{{{w_ns}}}rPr" in tags and f"{{{MATH_NS}}}t" in tags:
            assert tags.index(f"{{{w_ns}}}rPr") < tags.index(f"{{{MATH_NS}}}t")


def test_empty_nary_limit_hidden(tmp_path: Path) -> None:
    md_file = tmp_path / "nary.md"
    docx_file = tmp_path / "nary.docx"
    md_file.write_text("Sum without upper limit: $\\sum_{i} x_i$.\n", encoding="utf-8")

    warnings = convert_markdown_to_docx(md_file, docx_file)
    assert warnings == []
    with zipfile.ZipFile(docx_file, "r") as zf:
        root = etree.fromstring(zf.read("word/document.xml"))
    assert len(root.findall(f".//{{{MATH_NS}}}supHide")) >= 1
