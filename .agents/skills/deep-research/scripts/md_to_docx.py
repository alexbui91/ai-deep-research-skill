#!/usr/bin/env python3
"""Convert Deep Research Markdown reports to Word (.docx) with native OMML equations."""

from __future__ import annotations

import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import docx
import latex2mathml.converter
import mathml2omml
import mistune
import yaml
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree

MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

# Normalize \[...\] and \(...\) outside fenced code blocks or inline code spans.
CODE_FENCE_RE = re.compile(r"(^```[\s\S]*?^```|`[^`\n]+`)", re.MULTILINE)
CURRENCY_HEURISTIC_RE = re.compile(
    r"^\s*\d[\d,.]*(?:\s*(?:k|K|m|M|b|B|t|T|USD|EUR|VND|million|billion|trillion)\b)?(?:\s+(?:and|to|or|-|–)\s*)?$"
)


def normalize_math_delimiters(text: str) -> str:
    """Convert \\[...\\] and \\(...\\) to $$...$$ and $...$ outside code blocks."""
    parts = CODE_FENCE_RE.split(text)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        seg = re.sub(r"\\\[(.+?)\\\]", lambda m: f"\n$$\n{m.group(1).strip()}\n$$\n", seg, flags=re.DOTALL)
        seg = re.sub(r"\\\((.+?)\\\)", lambda m: f"${m.group(1).strip()}$", seg, flags=re.DOTALL)
        parts[i] = seg
    return "".join(parts)


def is_valid_inline_math(raw: str) -> bool:
    """Reject currency false positives like '$10M and $25M'."""
    if not raw or raw[0].isspace() or raw[-1].isspace():
        return False
    if CURRENCY_HEURISTIC_RE.match(raw):
        return False
    return True


def strip_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            meta = yaml.safe_load(text[4:end]) or {}
            return (meta if isinstance(meta, dict) else {}), text[end + 5 :]
    return {}, text


@lru_cache(maxsize=2048)
def mathml_for_latex(latex: str) -> str:
    return latex2mathml.converter.convert(latex)


def _strip_mathml_ns(mathml: str) -> str:
    root = etree.fromstring(mathml.encode("utf-8"))

    def clone(node: etree._Element) -> etree._Element:
        clean = etree.Element(etree.QName(node).localname)
        for k, v in node.attrib.items():
            clean.set(etree.QName(k).localname, v)
        clean.text = node.text
        clean.tail = node.tail
        for child in node:
            if isinstance(child.tag, str):
                clean.append(clone(child))
        return clean

    return etree.tostring(clone(root), encoding="unicode")


def _hide_empty_nary_limits(math_el: etree._Element) -> None:
    """Hide unused upper/lower limits on n-ary operators so Word omits empty boxes."""
    for nary in math_el.iter(f"{{{MATH_NS}}}nary"):
        pr = nary.find(f"{{{MATH_NS}}}naryPr")
        if pr is None:
            pr = etree.Element(f"{{{MATH_NS}}}naryPr")
            nary.insert(0, pr)
        for slot_name, hide_name, before_tags in (
            ("sub", "subHide", ("supHide", "ctrlPr")),
            ("sup", "supHide", ("ctrlPr",)),
        ):
            slot = nary.find(f"{{{MATH_NS}}}{slot_name}")
            if slot is None or len(slot) > 0 or (slot.text or "").strip():
                continue
            if pr.find(f"{{{MATH_NS}}}{hide_name}") is not None:
                continue
            hide = etree.Element(f"{{{MATH_NS}}}{hide_name}")
            hide.set(f"{{{MATH_NS}}}val", "1")
            anchor = next(
                (pr.find(f"{{{MATH_NS}}}{t}") for t in before_tags if pr.find(f"{{{MATH_NS}}}{t}") is not None),
                None,
            )
            if anchor is not None:
                pr.insert(list(pr).index(anchor), hide)
            else:
                pr.append(hide)


@lru_cache(maxsize=2048)
def omml_for_latex(latex: str) -> str:
    mml = mathml_for_latex(latex)
    return mathml2omml.convert(_strip_mathml_ns(mml))


def build_word_math_element(latex: str, display: bool = False, pt: float = 11.0) -> etree._Element:
    """Build native WordprocessingML <m:oMath> or <m:oMathPara> element from LaTeX."""
    omml = omml_for_latex(latex.strip())
    wrapper = etree.fromstring(f'<root xmlns:m="{MATH_NS}" xmlns:w="{W_NS}">{omml}</root>'.encode("utf-8"))
    omath = wrapper[0]

    _hide_empty_nary_limits(omath)

    # Style each <m:r> with Cambria Math WordprocessingML <w:rPr> placed after <m:rPr> and before <m:t>.
    sz_val = str(round(pt * 2))
    for m_run in omath.iter(f"{{{MATH_NS}}}r"):
        if m_run.find(f"{{{W_NS}}}rPr") is None:
            w_rpr = etree.Element(f"{{{W_NS}}}rPr")
            rfonts = etree.SubElement(w_rpr, f"{{{W_NS}}}rFonts")
            rfonts.set(f"{{{W_NS}}}ascii", "Cambria Math")
            rfonts.set(f"{{{W_NS}}}hAnsi", "Cambria Math")
            sz = etree.SubElement(w_rpr, f"{{{W_NS}}}sz")
            sz.set(f"{{{W_NS}}}val", sz_val)
            m_rpr = m_run.find(f"{{{MATH_NS}}}rPr")
            if m_rpr is not None:
                m_run.insert(list(m_run).index(m_rpr) + 1, w_rpr)
            else:
                m_run.insert(0, w_rpr)

    if not display:
        return omath

    if omath.tag == f"{{{MATH_NS}}}oMathPara":
        return omath

    para = etree.Element(f"{{{MATH_NS}}}oMathPara", nsmap={"m": MATH_NS})
    props = etree.SubElement(para, f"{{{MATH_NS}}}oMathParaPr")
    jc = etree.SubElement(props, f"{{{MATH_NS}}}jc")
    jc.set(f"{{{MATH_NS}}}val", "center")
    para.append(omath)
    return para


def add_hyperlink(paragraph: docx.text.paragraph.Paragraph, url: str, text: str, font_name: str, font_pt: float) -> None:
    """Append a clickable Word hyperlink preserving run styling."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        docx.opc.constants.RELATIONSHIP_TYPE.HYPERLINK,
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), font_name)
    rfonts.set(qn("w:hAnsi"), font_name)
    rfonts.set(qn("w:cs"), font_name)
    rpr.append(rfonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1D4ED8")
    rpr.append(color)

    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.append(underline)

    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(round(font_pt * 2)))
    rpr.append(sz)

    new_run.append(rpr)
    t_el = OxmlElement("w:t")
    t_el.text = text
    new_run.append(t_el)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _flatten_text(nodes: list[dict[str, Any]]) -> str:
    out: list[str] = []
    for n in nodes:
        if "raw" in n:
            out.append(str(n["raw"]))
        elif "children" in n:
            out.append(_flatten_text(n["children"]))
    return "".join(out)


def _set_cell_shading(cell: docx.table._Cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_table_borders(table: docx.table.Table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="64748B"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _set_paragraph_callout(paragraph: docx.text.paragraph.Paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    p_bdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        '<w:left w:val="single" w:sz="18" w:space="10" w:color="2563EB"/>'
        "</w:pBdr>"
    )
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F8FAFC"/>')
    ppr.append(p_bdr)
    ppr.append(shd)
    paragraph.paragraph_format.left_indent = Inches(0.18)
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(6)


def _set_code_block_style(paragraph: docx.text.paragraph.Paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F1F5F9"/>')
    ppr.append(shd)
    paragraph.paragraph_format.left_indent = Inches(0.15)
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(6)


def _add_page_number_footer(section: docx.section.Section, footer_label: str, font_name: str) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run(f"{footer_label}   |   Page ")
    r1.font.name = font_name
    r1.font.size = Pt(9)
    r1.font.color.rgb = RGBColor(100, 116, 139)

    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


class DocxMarkdownRenderer:
    def __init__(self, doc: docx.Document, font_name: str = "Times New Roman", base_pt: float = 11.0) -> None:
        self.doc = doc
        self.font_name = font_name
        self.base_pt = base_pt
        self.warnings: list[str] = []

    def _style_run(
        self,
        run: docx.text.run.Run,
        *,
        bold: bool = False,
        italic: bool = False,
        strike: bool = False,
        code: bool = False,
        pt: float | None = None,
        color: RGBColor | None = None,
    ) -> None:
        run.bold = bold
        run.italic = italic
        run.font.strike = strike
        run.font.name = "Menlo" if code else self.font_name
        run.font.size = Pt(pt or (self.base_pt - 1.0 if code else self.base_pt))
        if color is not None:
            run.font.color.rgb = color
        elif code:
            run.font.color.rgb = RGBColor(30, 41, 59)

    def render_inlines(
        self,
        paragraph: docx.text.paragraph.Paragraph,
        nodes: list[dict[str, Any]],
        *,
        bold: bool = False,
        italic: bool = False,
        strike: bool = False,
        pt: float | None = None,
        color: RGBColor | None = None,
    ) -> None:
        for node in nodes:
            ntype = node.get("type")
            if ntype == "text":
                run = paragraph.add_run(node.get("raw", ""))
                self._style_run(run, bold=bold, italic=italic, strike=strike, pt=pt, color=color)
            elif ntype == "softbreak":
                run = paragraph.add_run(" ")
                self._style_run(run, bold=bold, italic=italic, strike=strike, pt=pt, color=color)
            elif ntype == "linebreak":
                paragraph.add_run().add_break()
            elif ntype == "strong":
                self.render_inlines(paragraph, node.get("children", []), bold=True, italic=italic, strike=strike, pt=pt, color=color)
            elif ntype == "emphasis":
                self.render_inlines(paragraph, node.get("children", []), bold=bold, italic=True, strike=strike, pt=pt, color=color)
            elif ntype == "strikethrough":
                self.render_inlines(paragraph, node.get("children", []), bold=bold, italic=italic, strike=True, pt=pt, color=color)
            elif ntype == "codespan":
                run = paragraph.add_run(node.get("raw", ""))
                self._style_run(run, bold=bold, italic=italic, code=True, pt=pt)
            elif ntype == "link":
                url = (node.get("attrs") or {}).get("url") or ""
                label = _flatten_text(node.get("children", [])) or url
                if url.startswith(("http://", "https://", "mailto:")):
                    add_hyperlink(paragraph, url, label, self.font_name, pt or self.base_pt)
                else:
                    run = paragraph.add_run(label)
                    self._style_run(run, bold=bold, italic=italic, pt=pt, color=color)
            elif ntype == "inline_math":
                raw = node.get("raw", "")
                if not is_valid_inline_math(raw):
                    run = paragraph.add_run(f"${raw}$")
                    self._style_run(run, bold=bold, italic=italic, strike=strike, pt=pt, color=color)
                    continue
                try:
                    math_el = build_word_math_element(raw, display=False, pt=pt or self.base_pt)
                    paragraph._p.append(math_el)
                except Exception as exc:
                    self.warnings.append(f"Inline math fallback for {raw!r}: {exc}")
                    run = paragraph.add_run(f"${raw}$")
                    self._style_run(run, code=True, pt=pt)
            else:
                children = node.get("children")
                if children:
                    self.render_inlines(paragraph, children, bold=bold, italic=italic, strike=strike, pt=pt, color=color)
                elif "raw" in node:
                    run = paragraph.add_run(str(node["raw"]))
                    self._style_run(run, bold=bold, italic=italic, strike=strike, pt=pt, color=color)

    def render_blocks(self, blocks: list[dict[str, Any]], *, list_level: int = 0, ordered: bool | None = None) -> None:
        for idx, block in enumerate(blocks):
            btype = block.get("type")
            if btype == "blank_line":
                continue
            elif btype == "heading":
                level = min(4, max(1, int((block.get("attrs") or {}).get("level", 1))))
                p = self.doc.add_heading(level=level)
                p.clear()
                sizes = {1: 18.0, 2: 14.0, 3: 12.0, 4: 11.0}
                h_color = RGBColor(15, 23, 42) if level <= 2 else RGBColor(30, 41, 59)
                self.render_inlines(p, block.get("children", []), bold=True, pt=sizes[level], color=h_color)
            elif btype == "paragraph":
                p = self.doc.add_paragraph()
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.line_spacing = 1.15
                self.render_inlines(p, block.get("children", []))
            elif btype == "block_math":
                raw = (block.get("raw") or "").strip()
                p = self.doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(8)
                try:
                    math_el = build_word_math_element(raw, display=True, pt=self.base_pt)
                    p._p.append(math_el)
                except Exception as exc:
                    self.warnings.append(f"Display math fallback for {raw!r}: {exc}")
                    run = p.add_run(f"$${raw}$$")
                    self._style_run(run, code=True)
            elif btype == "block_quote":
                for sub in block.get("children", []):
                    if sub.get("type") == "paragraph":
                        p = self.doc.add_paragraph()
                        _set_paragraph_callout(p)
                        self.render_inlines(p, sub.get("children", []), color=RGBColor(30, 41, 59))
                    else:
                        self.render_blocks([sub])
            elif btype == "block_code":
                code_text = (block.get("raw") or "").rstrip("\n")
                p = self.doc.add_paragraph()
                _set_code_block_style(p)
                run = p.add_run(code_text)
                self._style_run(run, code=True, pt=9.5)
            elif btype == "list":
                is_ordered = bool((block.get("attrs") or {}).get("ordered", False))
                self.render_blocks(block.get("children", []), list_level=list_level + 1, ordered=is_ordered)
            elif btype == "list_item":
                style_name = "List Number" if ordered else "List Bullet"
                first_para = True
                for sub in block.get("children", []):
                    stype = sub.get("type")
                    if stype in ("paragraph", "block_text"):
                        p = self.doc.add_paragraph(style=style_name if first_para else None)
                        if list_level > 1:
                            p.paragraph_format.left_indent = Inches(0.25 * list_level)
                        p.paragraph_format.space_after = Pt(3)
                        self.render_inlines(p, sub.get("children", []))
                        first_para = False
                    elif stype == "list":
                        self.render_blocks([sub], list_level=list_level, ordered=ordered)
                    else:
                        self.render_blocks([sub], list_level=list_level, ordered=ordered)
            elif btype == "table":
                self._render_table(block)
            elif btype == "thematic_break":
                p = self.doc.add_paragraph()
                pPr = p._p.get_or_add_pPr()
                pPr.append(
                    parse_xml(
                        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CBD5E1"/></w:pBdr>'
                    )
                )

    def _render_table(self, table_node: dict[str, Any]) -> None:
        head_cells: list[dict[str, Any]] = []
        body_rows: list[list[dict[str, Any]]] = []
        for child in table_node.get("children", []):
            if child.get("type") == "table_head":
                head_cells = child.get("children", [])
            elif child.get("type") == "table_body":
                for row in child.get("children", []):
                    body_rows.append(row.get("children", []))

        ncols = len(head_cells) or (len(body_rows[0]) if body_rows else 0)
        if ncols == 0:
            return

        total_rows = (1 if head_cells else 0) + len(body_rows)
        tbl = self.doc.add_table(rows=total_rows, cols=ncols)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl)

        row_idx = 0
        if head_cells:
            tr_pr = tbl.rows[0]._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:tblHeader"))
            for c_idx, cell_node in enumerate(head_cells[:ncols]):
                cell = tbl.cell(0, c_idx)
                _set_cell_shading(cell, "1E293B")
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                self.render_inlines(p, cell_node.get("children", []), bold=True, pt=9.5, color=RGBColor(255, 255, 255))
            row_idx = 1

        for b_idx, row_cells in enumerate(body_rows):
            fill = "F8FAFC" if b_idx % 2 == 1 else "FFFFFF"
            for c_idx, cell_node in enumerate(row_cells[:ncols]):
                cell = tbl.cell(row_idx, c_idx)
                if fill != "FFFFFF":
                    _set_cell_shading(cell, fill)
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                self.render_inlines(p, cell_node.get("children", []), pt=9.5)
            row_idx += 1

        spacer = self.doc.add_paragraph()
        spacer.paragraph_format.space_after = Pt(4)


def convert_markdown_to_docx(
    input_path: Path,
    output_path: Path,
    font_name: str = "Times New Roman",
    base_pt: float = 11.0,
) -> list[str]:
    raw = input_path.read_text(encoding="utf-8")
    meta, body = strip_frontmatter(raw)
    body = normalize_math_delimiters(body)

    md_parser = mistune.create_markdown(renderer="ast", plugins=["table", "strikethrough", "math"])
    ast = md_parser(body)

    doc = docx.Document()
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        footer_title = str(meta.get("title") or input_path.stem)[:60]
        _add_page_number_footer(section, footer_title, font_name)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = font_name
    normal_style.font.size = Pt(base_pt)

    renderer = DocxMarkdownRenderer(doc, font_name=font_name, base_pt=base_pt)
    renderer.render_blocks(ast)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return renderer.warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown report to Word (.docx) with native OMML math.")
    parser.add_argument("input", type=Path, help="Input Markdown file")
    parser.add_argument("-o", "--output", type=Path, help="Output .docx path (defaults to input with .docx)")
    parser.add_argument("--font", default="Times New Roman", help="Base document font (default: Times New Roman)")
    parser.add_argument("--font-size", type=float, default=11.0, help="Base font size in pt (default: 11.0)")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"Input file not found: {args.input}", file=sys.stderr)
        return 2

    out = args.output or args.input.with_suffix(".docx")
    warnings = convert_markdown_to_docx(args.input, out, font_name=args.font, base_pt=args.font_size)
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    print(f"Wrote Word document: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
