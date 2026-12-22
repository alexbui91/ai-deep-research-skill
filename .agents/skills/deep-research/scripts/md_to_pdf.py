#!/usr/bin/env python3
"""Convert Deep Research Markdown reports (EN/VI + LaTeX math) to PDF via XeLaTeX."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import mistune
import yaml

CODE_FENCE_RE = re.compile(r"(^```[\s\S]*?^```|`[^`\n]+`)", re.MULTILINE)
CURRENCY_HEURISTIC_RE = re.compile(
    r"^\s*\d[\d,.]*(?:\s*(?:k|K|m|M|b|B|t|T|USD|EUR|VND|million|billion|trillion)\b)?(?:\s+(?:and|to|or|-|–)\s*)?$"
)

LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}
LATEX_ESCAPE_RE = re.compile(r"([\\&%$#_{}~^])")


def escape_latex(text: str) -> str:
    return LATEX_ESCAPE_RE.sub(lambda m: LATEX_SPECIAL[m.group(1)], text)


def normalize_math_delimiters(text: str) -> str:
    parts = CODE_FENCE_RE.split(text)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        seg = re.sub(r"\\\[(.+?)\\\]", lambda m: f"\n$$\n{m.group(1).strip()}\n$$\n", seg, flags=re.DOTALL)
        seg = re.sub(r"\\\((.+?)\\\)", lambda m: f"${m.group(1).strip()}$", seg, flags=re.DOTALL)
        parts[i] = seg
    return "".join(parts)


def is_valid_inline_math(raw: str) -> bool:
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


def find_xelatex() -> str:
    for candidate in (shutil.which("xelatex"), "/Library/TeX/texbin/xelatex", "/usr/texbin/xelatex"):
        if candidate and Path(candidate).exists():
            return candidate
    raise FileNotFoundError("xelatex not found on PATH or /Library/TeX/texbin/xelatex")


class LatexRenderer:
    def render_inlines(self, nodes: list[dict[str, Any]]) -> str:
        parts: list[str] = []
        for node in nodes:
            ntype = node.get("type")
            if ntype == "text":
                parts.append(escape_latex(node.get("raw", "")))
            elif ntype == "softbreak":
                parts.append(" ")
            elif ntype == "linebreak":
                parts.append(r"\\ ")
            elif ntype == "strong":
                parts.append(r"\textbf{" + self.render_inlines(node.get("children", [])) + "}")
            elif ntype == "emphasis":
                parts.append(r"\emph{" + self.render_inlines(node.get("children", [])) + "}")
            elif ntype == "strikethrough":
                parts.append(self.render_inlines(node.get("children", [])))
            elif ntype == "codespan":
                raw = node.get("raw", "")
                parts.append(r"\texttt{" + escape_latex(raw) + "}")
            elif ntype == "link":
                url = (node.get("attrs") or {}).get("url") or ""
                label = self.render_inlines(node.get("children", [])) or escape_latex(url)
                if url:
                    escaped_url = url.replace("%", r"\%").replace("#", r"\#")
                    parts.append(rf"\href{{{escaped_url}}}{{{label}}}")
                else:
                    parts.append(label)
            elif ntype == "inline_math":
                raw = node.get("raw", "")
                if not is_valid_inline_math(raw):
                    parts.append(escape_latex(f"${raw}$"))
                else:
                    parts.append(f"${raw}$")
            else:
                children = node.get("children")
                if children:
                    parts.append(self.render_inlines(children))
                elif "raw" in node:
                    parts.append(escape_latex(str(node["raw"])))
        return "".join(parts)

    def render_blocks(self, blocks: list[dict[str, Any]]) -> str:
        out: list[str] = []
        for block in blocks:
            btype = block.get("type")
            if btype == "blank_line":
                continue
            elif btype == "heading":
                level = int((block.get("attrs") or {}).get("level", 1))
                text = self.render_inlines(block.get("children", []))
                if level == 1:
                    out.append(rf"\section*{{{text}}}" + "\n" + rf"\addcontentsline{{toc}}{{section}}{{{text}}}")
                elif level == 2:
                    out.append(rf"\subsection*{{{text}}}" + "\n" + rf"\addcontentsline{{toc}}{{subsection}}{{{text}}}")
                elif level == 3:
                    out.append(rf"\subsubsection*{{{text}}}")
                else:
                    out.append(rf"\paragraph{{{text}}}")
            elif btype == "paragraph":
                out.append(self.render_inlines(block.get("children", [])) + "\n")
            elif btype == "block_math":
                raw = (block.get("raw") or "").strip()
                out.append("\\[\n" + raw + "\n\\]\n")
            elif btype == "block_quote":
                inner = self.render_blocks(block.get("children", [])).strip()
                out.append(
                    "\\begin{tcolorbox}[breakable,colback=slatebg,colframe=accentblue,boxrule=0pt,leftrule=2.5pt,arc=1pt,top=5pt,bottom=5pt,left=8pt,right=8pt]\n"
                    + inner
                    + "\n\\end{tcolorbox}\n"
                )
            elif btype == "block_code":
                raw = (block.get("raw") or "").rstrip("\n")
                out.append("\\begin{verbatim}\n" + raw + "\n\\end{verbatim}\n")
            elif btype == "list":
                ordered = bool((block.get("attrs") or {}).get("ordered", False))
                env = "enumerate" if ordered else "itemize"
                items_tex = self.render_blocks(block.get("children", []))
                out.append(f"\\begin{{{env}}}\n{items_tex}\\end{{{env}}}\n")
            elif btype == "list_item":
                inner_parts: list[str] = []
                for sub in block.get("children", []):
                    stype = sub.get("type")
                    if stype in ("paragraph", "block_text"):
                        inner_parts.append(self.render_inlines(sub.get("children", [])))
                    else:
                        inner_parts.append(self.render_blocks([sub]).strip())
                out.append("\\item " + "\n".join(p for p in inner_parts if p) + "\n")
            elif btype == "table":
                out.append(self._render_table(block))
            elif btype == "thematic_break":
                out.append("\\noindent\\rule{\\linewidth}{0.4pt}\\vspace{4pt}\n")
        return "\n".join(out)

    def _render_table(self, table_node: dict[str, Any]) -> str:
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
            return ""

        col_width = round(0.94 / ncols, 3)
        col_spec = " ".join([rf">{{\raggedright\arraybackslash}}p{{{col_width}\linewidth}}"] * ncols)

        lines: list[str] = [
            "\\small",
            f"\\begin{{longtable}}{{{col_spec}}}",
            "\\toprule",
        ]
        if head_cells:
            hdr = " & ".join(r"\textbf{" + self.render_inlines(c.get("children", [])) + "}" for c in head_cells[:ncols])
            lines.append(hdr + r" \\")
            lines.append(r"\midrule")
            lines.append(r"\endfirsthead")
            lines.append(r"\toprule")
            lines.append(hdr + r" \\")
            lines.append(r"\midrule")
            lines.append(r"\endhead")

        for row in body_rows:
            row_vals = [self.render_inlines(c.get("children", [])) for c in row[:ncols]]
            while len(row_vals) < ncols:
                row_vals.append("")
            lines.append(" & ".join(row_vals) + r" \\")
            lines.append(r"\addlinespace[3pt]")

        lines.extend(["\\bottomrule", "\\end{longtable}", "\\normalsize\n"])
        return "\n".join(lines)


def build_tex_document(
    body_tex: str,
    title: str,
    font_main: str = "Times New Roman",
    font_sans: str = "Helvetica Neue",
    font_mono: str = "Menlo",
) -> str:
    safe_title = escape_latex(title[:70])
    return rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage{{fontspec}}
\usepackage{{amsmath,amssymb}}
\usepackage{{geometry}}
\usepackage{{booktabs,longtable,array}}
\usepackage{{xcolor}}
\usepackage{{tcolorbox}}
\tcbuselibrary{{breakable}}
\usepackage{{enumitem}}
\usepackage{{fancyhdr}}
\usepackage[colorlinks=true,linkcolor=accentblue,urlcolor=accentblue,citecolor=accentblue,breaklinks=true]{{hyperref}}

\geometry{{margin=0.8in,headheight=14pt}}
\setmainfont{{{font_main}}}
\setsansfont{{{font_sans}}}
\setmonofont{{{font_mono}}}[Scale=0.85]

\definecolor{{accentblue}}{{HTML}}{{1D4ED8}}
\definecolor{{slatebg}}{{HTML}}{{F8FAFC}}
\definecolor{{mutedgray}}{{HTML}}{{64748B}}

\setlength{{\parskip}}{{5pt}}
\setlength{{\parindent}}{{0pt}}
\setlist{{nosep,leftmargin=1.4em}}

\pagestyle{{fancy}}
\fancyhf{{}}
\lhead{{\small\color{{mutedgray}} {safe_title}}}
\rfoot{{\small\color{{mutedgray}} \thepage}}
\renewcommand{{\headrulewidth}}{{0.3pt}}

\begin{{document}}
{body_tex}
\end{{document}}
"""


def convert_markdown_to_pdf(
    input_path: Path,
    output_path: Path,
    keep_tex: bool = False,
    font_main: str = "Times New Roman",
) -> None:
    raw = input_path.read_text(encoding="utf-8")
    meta, body = strip_frontmatter(raw)
    body = normalize_math_delimiters(body)

    md_parser = mistune.create_markdown(renderer="ast", plugins=["table", "strikethrough", "math"])
    ast = md_parser(body)
    body_tex = LatexRenderer().render_blocks(ast)
    title = str(meta.get("title") or input_path.stem)
    full_tex = build_tex_document(body_tex, title=title, font_main=font_main)

    xelatex = find_xelatex()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        tex_file = tmp / "report.tex"
        tex_file.write_text(full_tex, encoding="utf-8")
        if keep_tex:
            output_path.with_suffix(".tex").write_text(full_tex, encoding="utf-8")

        env = os.environ.copy()
        env["PATH"] = f"/Library/TeX/texbin:{env.get('PATH', '')}"
        for _ in range(2):
            proc = subprocess.run(
                [xelatex, "-interaction=nonstopmode", "-halt-on-error", "report.tex"],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                tail = "\n".join((proc.stdout + "\n" + proc.stderr).splitlines()[-35:])
                raise RuntimeError(f"xelatex compilation failed:\n{tail}")

        shutil.copy2(tmp / "report.pdf", output_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert Markdown report to PDF via XeLaTeX.")
    parser.add_argument("input", type=Path, help="Input Markdown file")
    parser.add_argument("-o", "--output", type=Path, help="Output .pdf path (defaults to input with .pdf)")
    parser.add_argument("--font", default="Times New Roman", help="Main Unicode font (default: Times New Roman)")
    parser.add_argument("--keep-tex", action="store_true", help="Write intermediate .tex next to output PDF")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"Input file not found: {args.input}", file=sys.stderr)
        return 2

    out = args.output or args.input.with_suffix(".pdf")
    try:
        convert_markdown_to_pdf(args.input, out, keep_tex=args.keep_tex, font_main=args.font)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote PDF document: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
