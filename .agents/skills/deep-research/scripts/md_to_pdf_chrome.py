#!/usr/bin/env python3
"""Convert Deep Research Markdown reports (EN/VI + LaTeX math + local images) to PDF via Chrome Headless.

Features:
- Offline LaTeX-to-MathML rendering via latex2mathml (no CDN / network calls)
- Relative-path staging & optimization of local images into temp opt_assets/ (avoids mistune #harmful-link)
- Locked <figure> + <figcaption> blocks and styled tables with repeating headers
- Deterministic ASCII heading slugs (h2/h3/h4) for clickable internal links (including math/Unicode titles)
- Auto-generated clickable Table of Contents (EN/VI) with dotted leaders and two-pass exact page numbers
- Native collapsible PDF sidebar bookmarks (Outline) via PyMuPDF
"""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any

import latex2mathml.converter as l2m
import mistune
import yaml
from PIL import Image

try:
    import pymupdf
except ImportError:
    try:
        import fitz as pymupdf  # type: ignore[no-redef]
    except ImportError:
        pymupdf = None

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]

CODE_RE = re.compile(r"(```[\s\S]*?```|`[^`\n]+`)")
CURRENCY_RE = re.compile(
    r"^\s*\d[\d,.]*(?:\s*(?:k|K|m|M|b|B|t|T|USD|EUR|VND|million|billion|trillion)\b)?\s*$"
)
IMG_MD_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"<(h[2-4])(\s[^>]*)?>([\s\S]*?)</\1>", re.IGNORECASE)
TOC_TITLE_SET = {"table of contents", "contents", "mục lục", "muc luc"}
TOC_H2_RE = re.compile(
    r"(<h2\b[^>]*>\s*(?:Table\s+of\s+Contents|Contents|Mục\s+lục)\s*</h2>)",
    re.IGNORECASE,
)


def find_chrome() -> str:
    for cand in CHROME_CANDIDATES:
        if cand and Path(cand).is_file():
            return cand
    raise FileNotFoundError(
        "Google Chrome / Chromium not found. Install Chrome or ensure google-chrome/chromium is on PATH."
    )


def strip_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            meta = yaml.safe_load(text[4:end]) or {}
            return (meta if isinstance(meta, dict) else {}), text[end + 5 :]
    return {}, text


def html_to_plain(snippet: str) -> str:
    txt = re.sub(r"<[^>]+>", "", snippet)
    return re.sub(r"\s+", " ", html.unescape(txt)).strip()


def slugify_heading(plain: str, used: dict[str, int]) -> str:
    """Create a deterministic, ASCII-safe slug (immune to Chrome PDF percent-encoding)."""
    norm = unicodedata.normalize("NFKD", plain).encode("ascii", "ignore").decode("ascii")
    base = norm.lower()
    base = re.sub(r"[^\w\s-]", "", base)
    base = re.sub(r"[\s_-]+", "-", base).strip("-")
    if not base:
        base = "section"
    count = used.get(base, 0)
    used[base] = count + 1
    return base if count == 0 else f"{base}-{count}"


def assign_heading_ids(content_html: str) -> tuple[str, list[dict[str, Any]]]:
    used: dict[str, int] = {}
    headings: list[dict[str, Any]] = []

    def repl(m: re.Match[str]) -> str:
        tag = m.group(1).lower()
        attrs = m.group(2) or ""
        inner = m.group(3)
        plain = html_to_plain(inner)
        id_match = re.search(r'\bid="([^"]+)"', attrs)
        if id_match:
            slug = id_match.group(1)
            used[slug] = used.get(slug, 0) + 1
        else:
            slug = slugify_heading(plain, used)
            attrs = f'{attrs} id="{html.escape(slug, quote=True)}"'
        headings.append(
            {
                "level": int(tag[1]),
                "id": slug,
                "html": inner,
                "text": plain,
            }
        )
        return f"<{tag}{attrs}>{inner}</{tag}>"

    return HEADING_RE.sub(repl, content_html), headings


def _is_toc_heading(heading: dict[str, Any]) -> bool:
    return heading["level"] == 2 and heading["text"].strip().lower() in TOC_TITLE_SET


def build_toc_html(
    headings: list[dict[str, Any]],
    page_map: dict[str, int] | None = None,
) -> str:
    entries = [h for h in headings if not _is_toc_heading(h)]
    if not entries:
        return ""

    groups: list[list[dict[str, Any]]] = []
    for h in entries:
        if h["level"] == 2 or not groups:
            groups.append([h])
        else:
            groups[-1].append(h)

    parts = ['<nav class="toc-nav" aria-label="Table of Contents">']
    for grp in groups:
        parts.append('<div class="toc-group">')
        for h in grp:
            lvl = h["level"]
            slug = html.escape(h["id"], quote=True)
            title_html = re.sub(r"</?a\b[^>]*>", "", h["html"])
            pg_str = str(page_map[h["id"]]) if (page_map and h["id"] in page_map) else "--"
            parts.append(
                f'<a class="toc-row toc-lv{lvl}" href="#{slug}">'
                f'<span class="toc-title">{title_html}</span>'
                f'<span class="toc-dots"></span>'
                f'<span class="toc-pg">{pg_str}</span>'
                f"</a>"
            )
        parts.append("</div>")
    parts.append("</nav>")
    return "\n".join(parts)


def _find_matching_list_end(html_str: str, start_idx: int, tag: str) -> int:
    token_re = re.compile(rf"<(/?){tag}\b[^>]*>", re.IGNORECASE)
    depth = 0
    for m in token_re.finditer(html_str, start_idx):
        if m.group(1) == "/":
            depth -= 1
            if depth == 0:
                return m.end()
        else:
            depth += 1
    return -1


def inject_toc_block(content_html: str, toc_html: str) -> tuple[str, bool]:
    if not toc_html:
        return content_html, False

    m = TOC_H2_RE.search(content_html)
    if not m:
        return content_html, False

    after = m.end()
    ws_match = re.match(r"\s*", content_html[after:])
    list_start = after + (ws_match.end() if ws_match else 0)
    list_open = re.match(r"<(ul|ol)\b[^>]*>", content_html[list_start:], re.IGNORECASE)
    replace_end = list_start
    if list_open:
        tag = list_open.group(1).lower()
        found_end = _find_matching_list_end(content_html, list_start, tag)
        if found_end != -1:
            replace_end = found_end

    updated = content_html[:after] + "\n" + toc_html + "\n" + content_html[replace_end:]
    return updated, True


def convert_math_to_placeholders(body: str) -> tuple[str, dict[str, str]]:
    store: dict[str, str] = {}

    def put(tex: str, display: bool = False) -> str:
        key = f"MATHPLACEHOLDER{len(store)}END"
        try:
            mml = l2m.convert(tex.strip(), display="block" if display else "inline")
        except Exception:
            mml = f'<code class="math-fallback">{html.escape(tex)}</code>'
        store[key] = mml
        return key

    parts = CODE_RE.split(body)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        seg = re.sub(r"\\\[(.+?)\\\]", lambda m: "\n" + put(m.group(1), True) + "\n", seg, flags=re.DOTALL)
        seg = re.sub(r"\$\$(.+?)\$\$", lambda m: "\n" + put(m.group(1), True) + "\n", seg, flags=re.DOTALL)
        seg = re.sub(r"\\\((.+?)\\\)", lambda m: put(m.group(1), False), seg, flags=re.DOTALL)

        def repl_inline(m: re.Match[str]) -> str:
            inner = m.group(1)
            if not inner or inner[0].isspace() or inner[-1].isspace() or CURRENCY_RE.match(inner):
                return m.group(0)
            return put(inner, False)

        seg = re.sub(r"(?<!\\)\$([^$\n]+?)(?<!\\)\$", repl_inline, seg)
        seg = seg.replace(r"\$", "$")
        parts[i] = seg
    return "".join(parts), store


def optimize_local_image(src: Path, opt_dir: Path, max_w: int = 1650) -> str:
    safe_stem = "__".join(src.name.split())
    unique_prefix = f"{abs(hash(str(src.resolve()))) % 1_000_000:06d}_"
    im = Image.open(src)
    w, h = im.size
    if w > max_w:
        nh = int(round(h * max_w / w))
        im = im.resize((max_w, nh), Image.LANCZOS)

    fsize = src.stat().st_size
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if fsize > 380_000:
        if has_alpha:
            bg = Image.new("RGB", im.size, (255, 255, 255))
            im_rgba = im.convert("RGBA")
            bg.paste(im_rgba, mask=im_rgba.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        dst = opt_dir / f"{unique_prefix}{Path(safe_stem).stem}.jpg"
        im.save(dst, "JPEG", quality=88, optimize=True)
    else:
        dst = opt_dir / f"{unique_prefix}{safe_stem}"
        if src.suffix.lower() in (".jpg", ".jpeg"):
            im.convert("RGB").save(dst, "JPEG", quality=90, optimize=True)
        else:
            im.save(dst, "PNG", optimize=True)
    return f"opt_assets/{dst.name}"


def render_pdf_with_chrome(chrome: str, html_path: Path, out_pdf: Path) -> None:
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out_pdf}",
            "--virtual-time-budget=20000",
            html_path.as_uri(),
        ],
        capture_output=True,
        text=True,
        timeout=180,
        check=True,
    )


def extract_heading_destinations(pdf_path: Path) -> tuple[dict[str, int], dict[str, dict[str, Any]]]:
    if pymupdf is None:
        return {}, {}
    doc = pymupdf.open(pdf_path)
    try:
        raw_names = doc.resolve_names() or {}
        names: dict[str, dict[str, Any]] = {}
        page_map: dict[str, int] = {}
        for slug, info in raw_names.items():
            decoded = urllib.parse.unquote(slug)
            names[slug] = info
            names[decoded] = info
            if "page" in info:
                pg = int(info["page"]) + 1
                page_map[slug] = pg
                page_map[decoded] = pg
        return page_map, names
    finally:
        doc.close()


def apply_pdf_outline(
    pdf_path: Path,
    headings: list[dict[str, Any]],
    names: dict[str, dict[str, Any]],
) -> int:
    if pymupdf is None:
        return 0
    doc = pymupdf.open(pdf_path)
    try:
        toc_rows: list[list[Any]] = []
        last_level = 0
        for h in headings:
            info = names.get(h["id"])
            if not info or "page" not in info:
                continue
            raw_level = max(1, h["level"] - 1)  # h2->1, h3->2, h4->3
            level = 1 if last_level == 0 else min(raw_level, last_level + 1)
            last_level = level
            page_1based = int(info["page"]) + 1
            toc_rows.append([level, h["text"], page_1based])
        if toc_rows:
            doc.set_toc(toc_rows)
            tmp_out = pdf_path.with_suffix(".toc_tmp.pdf")
            doc.save(tmp_out, deflate=True)
            doc.close()
            tmp_out.replace(pdf_path)
            return len(toc_rows)
        return 0
    finally:
        if not doc.is_closed:
            doc.close()


def build_css(
    short_title: str,
    date_str: str,
    footer_label: str = "Academic Deep Research Report",
    toc_page_break: bool = False,
) -> str:
    safe_title = short_title.replace('"', '\\"')
    safe_date = date_str.replace('"', '\\"')
    safe_footer = footer_label.replace('"', '\\"')
    toc_break_css = (
        """
  h2#table-of-contents, h2#contents, h2#muc-luc {
    break-before: page;
    page-break-before: always;
    margin-top: 0;
  }
  .toc-nav {
    break-after: page;
    page-break-after: always;
  }"""
        if toc_page_break
        else ""
    )
    return f"""
  @page {{
    size: A4 portrait;
    margin: 15mm 13mm 16mm 13mm;
    @top-left {{
      content: "{safe_title}";
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7pt;
      color: #64748b;
      border-bottom: 0.5pt solid #e2e8f0;
      padding-bottom: 3pt;
      margin-bottom: 6pt;
    }}
    @top-right {{
      content: "{safe_date}";
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7pt;
      color: #64748b;
      border-bottom: 0.5pt solid #e2e8f0;
      padding-bottom: 3pt;
      margin-bottom: 6pt;
    }}
    @bottom-left {{
      content: "{safe_footer}";
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7pt;
      color: #94a3b8;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
      font-size: 7pt;
      font-weight: 600;
      color: #475569;
    }}
  }}
  @page :first {{
    margin-top: 13mm;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    font-size: 8.6pt;
    line-height: 1.44;
    color: #1e293b;
    margin: 0;
    padding: 0;
    background: #ffffff;
  }}
  .title-banner {{
    border-top: 3.5pt solid #0f172a;
    border-bottom: 1pt solid #cbd5e1;
    padding: 12pt 0 11pt 0;
    margin-bottom: 12pt;
  }}
  .title-kicker {{
    font-size: 7.2pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #2563eb;
    margin-bottom: 4pt;
  }}
  .title-banner h1 {{
    font-size: 18pt;
    line-height: 1.22;
    font-weight: 800;
    color: #0f172a;
    margin: 0 0 8pt 0;
    letter-spacing: -0.015em;
  }}
  .meta-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 6pt;
    font-size: 7.2pt;
    color: #334155;
  }}
  .meta-pill {{
    background: #f1f5f9;
    border: 0.6pt solid #cbd5e1;
    border-radius: 3pt;
    padding: 2pt 6pt;
    font-weight: 600;
  }}
  h2 {{
    font-size: 12.6pt;
    font-weight: 750;
    color: #0f172a;
    border-bottom: 1.2pt solid #1e40af;
    padding-bottom: 2.5pt;
    margin: 16pt 0 7pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.2pt;
    font-weight: 700;
    color: #1e3a8a;
    margin: 12pt 0 5pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  h4 {{
    font-size: 9pt;
    font-weight: 700;
    color: #0f172a;
    margin: 10pt 0 4pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 5.5pt 0;
    text-align: justify;
    hyphens: auto;
  }}
  p:has(> strong:only-child) {{
    text-align: left;
    margin: 8.5pt 0 3pt 0;
    color: #0f172a;
    font-size: 8.5pt;
    break-after: avoid;
    page-break-after: avoid;
  }}
  blockquote {{
    margin: 6pt 0 9pt 0;
    padding: 6.5pt 10pt;
    background: #f8fafc;
    border-left: 2.8pt solid #2563eb;
    border-radius: 0 3pt 3pt 0;
    font-size: 8pt;
    color: #334155;
    break-inside: avoid;
  }}
  blockquote p {{ margin: 0 0 3pt 0; text-align: left; }}
  blockquote p:last-child {{ margin-bottom: 0; }}
  a {{ color: #1d4ed8; text-decoration: none; }}
  code {{
    font-family: "SF Mono", "Menlo", "Consolas", monospace;
    font-size: 7.6pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 0.5pt 2.4pt;
    border-radius: 2pt;
    border: 0.35pt solid #e2e8f0;
  }}
  pre {{
    background: #f8fafc;
    border: 0.5pt solid #cbd5e1;
    border-radius: 3pt;
    padding: 6pt 8pt;
    overflow-x: auto;
    font-size: 7.2pt;
    line-height: 1.38;
    break-inside: avoid;
  }}
  pre code {{ background: transparent; border: none; padding: 0; }}
  ul, ol {{ margin: 3pt 0 6pt 0; padding-left: 15pt; }}
  li {{ margin-bottom: 2.6pt; text-align: justify; }}
  li > p {{ margin-bottom: 3pt; }}
  .table-wrap {{ margin: 7pt 0 10pt 0; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 6.8pt;
    line-height: 1.32;
    table-layout: auto;
  }}
  thead {{ display: table-header-group; }}
  tr {{ break-inside: avoid; page-break-inside: avoid; }}
  th {{
    background: #0f172a;
    color: #f8fafc;
    font-weight: 700;
    text-align: left;
    padding: 4pt 4.5pt;
    border: 0.45pt solid #0f172a;
    vertical-align: bottom;
  }}
  td {{
    padding: 3.8pt 4.5pt;
    border: 0.45pt solid #cbd5e1;
    vertical-align: top;
    word-wrap: break-word;
    overflow-wrap: break-word;
  }}
  tbody tr:nth-child(even) td {{ background: #f8fafc; }}
  td code {{ font-size: 6.4pt; padding: 0.2pt 1.5pt; background: transparent; border: none; }}
  figure.report-fig {{
    margin: 5.5pt 0 9pt 0;
    padding: 5pt 6pt 4.5pt 6pt;
    background: #ffffff;
    border: 0.6pt solid #cbd5e1;
    border-radius: 3.5pt;
    text-align: center;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  figure.report-fig img {{
    max-width: 100%;
    max-height: 94mm;
    width: auto;
    height: auto;
    display: block;
    margin: 0 auto 4pt auto;
    object-fit: contain;
  }}
  figure.report-fig figcaption {{
    font-size: 7.2pt;
    line-height: 1.36;
    color: #475569;
    text-align: left;
    font-style: italic;
    border-top: 0.4pt solid #e2e8f0;
    padding-top: 3.5pt;
  }}
  figure.report-fig figcaption code {{ font-style: normal; font-size: 6.7pt; background: #f8fafc; }}
  math {{
    font-size: 98%;
    font-family: "STIX Two Math", "Cambria Math", "Latin Modern Math", serif;
  }}
  .toc-nav {{
    margin: 6pt 0 10pt 0;
    padding: 9pt 11pt;
    background: #f8fafc;
    border: 0.6pt solid #cbd5e1;
    border-left: 3pt solid #1e40af;
    border-radius: 3.5pt;
  }}
  .toc-group {{
    break-inside: avoid;
    page-break-inside: avoid;
    margin-bottom: 4pt;
  }}
  .toc-group:last-child {{ margin-bottom: 0; }}
  .toc-row {{
    display: flex;
    align-items: baseline;
    gap: 4pt;
    text-decoration: none;
    line-height: 1.3;
    padding: 0.7pt 0;
  }}
  .toc-row .toc-title {{
    flex: 0 1 auto;
    min-width: 0;
  }}
  .toc-row .toc-dots {{
    flex: 1 1 8pt;
    border-bottom: 0.55pt dotted #cbd5e1;
    transform: translateY(-2pt);
  }}
  .toc-row .toc-pg {{
    flex: 0 0 auto;
    min-width: 15pt;
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-weight: 600;
    color: #475569;
  }}
  .toc-lv2 {{
    font-size: 8.35pt;
    font-weight: 700;
    color: #0f172a;
    margin-top: 1.8pt;
  }}
  .toc-lv2 .toc-dots {{ border-bottom-color: #94a3b8; }}
  .toc-lv2 .toc-pg {{ color: #1e3a8a; }}
  .toc-lv3 {{
    font-size: 7.5pt;
    font-weight: 500;
    color: #1e293b;
    padding-left: 11pt;
  }}
  .toc-lv4 {{
    font-size: 6.8pt;
    font-weight: 400;
    color: #475569;
    padding-left: 22pt;
    line-height: 1.24;
  }}
  .toc-row code {{
    font-size: 0.9em;
    background: transparent;
    border: none;
    padding: 0;
    color: inherit;
  }}
{toc_break_css}
"""


def convert_markdown_to_pdf_chrome(
    md_path: Path,
    out_pdf: Path,
    toc_page_break: bool | None = None,
) -> dict[str, int]:
    """Convert Markdown to PDF via Chrome Headless with clickable TOC and bookmarks.

    Returns summary counts: pages, images, math, bookmarks.
    """
    md_path = md_path.resolve()
    out_pdf = out_pdf.resolve()
    if not md_path.is_file():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")

    chrome = find_chrome()
    raw = md_path.read_text(encoding="utf-8")
    meta, body = strip_frontmatter(raw)
    body_nomath, math_store = convert_math_to_placeholders(body)

    with tempfile.TemporaryDirectory(prefix="md2pdf_") as tmp:
        tmp_dir = Path(tmp)
        opt_dir = tmp_dir / "opt_assets"
        opt_dir.mkdir(parents=True, exist_ok=True)

        img_map: dict[str, str] = {}

        def repl_img(m: re.Match[str]) -> str:
            alt, target = m.group(1), m.group(2).strip()
            if re.match(r"^https?://", target):
                return m.group(0)
            src = Path(target) if target.startswith("/") else (md_path.parent / target)
            if not src.is_file():
                print(f"WARN: image not found, keeping reference: {target}", file=sys.stderr)
                return m.group(0)
            if target not in img_map:
                img_map[target] = optimize_local_image(src, opt_dir)
            return f"![{alt}]({img_map[target]})"

        body_ready = IMG_MD_RE.sub(repl_img, body_nomath)

        parser = mistune.create_markdown(escape=False, plugins=["table", "strikethrough", "url"])
        content_html = parser(body_ready)

        harmful = content_html.count("#harmful-link")
        if harmful:
            raise RuntimeError(f"Unexpected {harmful} sanitized #harmful-link reference(s) in HTML.")

        for key, mml in math_store.items():
            content_html = content_html.replace(key, mml)

        fig_pair_re = re.compile(
            r"<p>\s*(<img\s[^>]+>)\s*</p>\s*<p>\s*<em>((?:Figure\s+[^<]|[\s\S])*?)</em>\s*</p>",
            re.IGNORECASE,
        )
        n_figs = 0

        def wrap_fig(m: re.Match[str]) -> str:
            nonlocal n_figs
            n_figs += 1
            return f'<figure class="report-fig">{m.group(1)}<figcaption>{m.group(2)}</figcaption></figure>'

        content_html = fig_pair_re.sub(wrap_fig, content_html)
        content_html = re.sub(
            r"<p>\s*(<img\s[^>]+>)\s*</p>",
            r'<figure class="report-fig">\1</figure>',
            content_html,
        )
        content_html = content_html.replace("<table>", '<div class="table-wrap"><table>').replace(
            "</table>", "</table></div>"
        )

        h1_match = re.search(r"<h1>([\s\S]*?)</h1>", content_html)
        doc_title = h1_match.group(1) if h1_match else str(meta.get("title", md_path.stem))
        if h1_match:
            content_html = content_html[: h1_match.start()] + content_html[h1_match.end() :]
        title_plain = re.sub(r"<[^>]+>", "", doc_title)
        short_title = title_plain if len(title_plain) <= 68 else title_plain[:65].rstrip() + "..."
        date_str = str(meta.get("date", ""))
        lang = str(meta.get("language", "en"))
        footer_label = str(meta.get("footer", "Academic Deep Research Report"))

        pills = []
        if meta.get("mode"):
            pills.append(f'<span class="meta-pill">Mode: {html.escape(str(meta["mode"]))}</span>')
        if meta.get("depth"):
            pills.append(f'<span class="meta-pill">Depth: {html.escape(str(meta["depth"]))}</span>')
        if meta.get("time_horizon"):
            pills.append(f'<span class="meta-pill">Horizon: {html.escape(str(meta["time_horizon"]))}</span>')
        if date_str:
            pills.append(f'<span class="meta-pill">Date: {html.escape(date_str)}</span>')
        if n_figs:
            pills.append(f'<span class="meta-pill">Figures: {n_figs}</span>')

        body_html_with_ids, headings = assign_heading_ids(content_html)
        toc_placeholder_html = build_toc_html(headings, page_map=None)
        content_pass1, has_toc = inject_toc_block(body_html_with_ids, toc_placeholder_html)

        use_toc_page_break = (len(headings) >= 12) if toc_page_break is None else toc_page_break
        css_text = build_css(
            short_title=short_title,
            date_str=date_str,
            footer_label=footer_label,
            toc_page_break=has_toc and use_toc_page_break,
        )

        def build_html_doc(main_html: str) -> str:
            return f"""<!DOCTYPE html>
<html lang="{html.escape(lang, quote=True)}">
<head>
<meta charset="utf-8">
<title>{html.escape(title_plain)}</title>
<style>{css_text}</style>
</head>
<body>
  <header class="title-banner">
    <div class="title-kicker">Academic Deep Research Report</div>
    <h1>{doc_title}</h1>
    {f'<div class="meta-pills">{"".join(pills)}</div>' if pills else ''}
  </header>
  <main>
    {main_html}
  </main>
</body>
</html>
"""

        html_path = tmp_dir / "report.html"
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(build_html_doc(content_pass1), encoding="utf-8")

        if has_toc and pymupdf is not None:
            pass1_pdf = tmp_dir / "pass1.pdf"
            render_pdf_with_chrome(chrome, html_path, pass1_pdf)
            page_map, _ = extract_heading_destinations(pass1_pdf)
            toc_final_html = build_toc_html(headings, page_map=page_map)
            content_final, _ = inject_toc_block(body_html_with_ids, toc_final_html)
            html_path.write_text(build_html_doc(content_final), encoding="utf-8")

        render_pdf_with_chrome(chrome, html_path, out_pdf)

    n_outline = 0
    if pymupdf is not None:
        _, final_names = extract_heading_destinations(out_pdf)
        n_outline = apply_pdf_outline(out_pdf, headings, final_names)

    size_mb = out_pdf.stat().st_size / (1024 * 1024)
    pages = 0
    total_imgs = len(img_map)
    if pymupdf is not None:
        doc = pymupdf.open(out_pdf)
        pages = len(doc)
        total_imgs = sum(len(p.get_images()) for p in doc)
        doc.close()
        toc_note = f", {n_outline} bookmarks" if n_outline else ""
        print(
            f"OK: {out_pdf} ({pages} pages, {total_imgs} images, "
            f"{len(math_store)} math{toc_note}, {size_mb:.2f} MB)"
        )
    else:
        print(f"OK: {out_pdf} ({total_imgs} images, {len(math_store)} math, {size_mb:.2f} MB)")

    return {
        "pages": pages,
        "images": total_imgs,
        "math": len(math_store),
        "bookmarks": n_outline,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Markdown report to PDF via Chrome Headless with clickable TOC and PDF bookmarks."
    )
    parser.add_argument("input", type=Path, help="Input Markdown file")
    parser.add_argument("output_pos", nargs="?", type=Path, help="Optional positional output .pdf path")
    parser.add_argument("-o", "--output", type=Path, help="Output .pdf path (defaults to input with .pdf)")
    parser.add_argument(
        "--no-toc-page-break",
        action="store_true",
        help="Do not force page breaks before and after the Table of Contents",
    )
    args = parser.parse_args()

    if args.output_pos and args.output:
        parser.error("Specify output either positionally or with -o/--output, not both.")
    out = args.output or args.output_pos or args.input.with_suffix(".pdf")
    toc_pb: bool | None = False if args.no_toc_page_break else None

    try:
        convert_markdown_to_pdf_chrome(args.input, out, toc_page_break=toc_pb)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
