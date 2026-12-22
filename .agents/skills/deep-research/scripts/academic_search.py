#!/usr/bin/env python3
"""Query public AI/academic literature APIs and return normalized JSON or Markdown."""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

USER_AGENT = "AntigravityDeepResearch/1.0 (academic-literature-skill)"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def _http_get(url: str, timeout: int = 20, retries: int = 2) -> bytes:
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 503) and attempt < retries:
                time.sleep(min(4.0, 1.5 * (attempt + 1)))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def _http_get_json(url: str, timeout: int = 20) -> Any:
    return json.loads(_http_get(url, timeout=timeout).decode("utf-8"))


def _clean_ws(text: str | None) -> str:
    return " ".join((text or "").split())


def search_arxiv(query: str, limit: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {"search_query": f"all:{query}", "start": 0, "max_results": limit, "sortBy": "relevance"}
    )
    raw = _http_get(f"https://export.arxiv.org/api/query?{params}")
    root = ET.fromstring(raw)
    results: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        entry_id = _clean_ws(entry.findtext("atom:id", "", ATOM_NS))
        title = _clean_ws(entry.findtext("atom:title", "", ATOM_NS))
        summary = _clean_ws(entry.findtext("atom:summary", "", ATOM_NS))
        published = _clean_ws(entry.findtext("atom:published", "", ATOM_NS))
        authors = [
            _clean_ws(a.findtext("atom:name", "", ATOM_NS))
            for a in entry.findall("atom:author", ATOM_NS)
        ]
        journal_ref = _clean_ws(entry.findtext("arxiv:journal_ref", "", ATOM_NS))
        doi = _clean_ws(entry.findtext("arxiv:doi", "", ATOM_NS))
        pdf_url = entry_id.replace("/abs/", "/pdf/") if "/abs/" in entry_id else entry_id
        results.append(
            {
                "source": "arxiv",
                "title": title,
                "authors": authors[:6],
                "year": published[:4] if len(published) >= 4 else "",
                "venue": journal_ref or "arXiv Preprint",
                "tier": "Primary-PeerReviewed" if journal_ref else "Primary-Preprint",
                "url": entry_id,
                "pdf_url": pdf_url,
                "doi": doi or None,
                "abstract_snippet": summary[:400],
            }
        )
    return results


def search_openreview(query: str, limit: int) -> list[dict[str, Any]]:
    fetch_limit = min(50, max(limit * 3, 15))
    params = urllib.parse.urlencode({"term": query, "limit": fetch_limit})
    data = None
    api_used = "v2"
    for base, ver in (
        ("https://api2.openreview.net/notes/search", "v2"),
        ("https://api.openreview.net/notes/search", "v1"),
    ):
        try:
            data = _http_get_json(f"{base}?{params}")
            api_used = ver
            break
        except urllib.error.HTTPError:
            continue
    if not data:
        return []

    results: list[dict[str, Any]] = []
    for note in data.get("notes", []):
        content = note.get("content", {})

        def _val(key: str) -> Any:
            v = content.get(key)
            return v.get("value") if isinstance(v, dict) else v

        title = _clean_ws(str(_val("title") or ""))
        if not title:
            continue
        forum = note.get("forum") or note.get("id", "")
        venue = _val("venue") or _val("venueid") or "OpenReview Submission"
        authors = _val("authors") or []
        abstract = _clean_ws(str(_val("abstract") or _val("TLDR") or ""))
        cdate = note.get("cdate") or note.get("tcdate")
        year = ""
        if isinstance(cdate, int):
            import datetime as _dt

            year = str(_dt.datetime.fromtimestamp(cdate / 1000, tz=_dt.timezone.utc).year)
        venue_lower = str(venue).lower()
        tier = (
            "Primary-PeerReviewed"
            if any(k in venue_lower for k in ("oral", "spotlight", "poster", "accept", "tmlr"))
            and "reject" not in venue_lower
            and "withdrawn" not in venue_lower
            else "Primary-Preprint"
        )
        results.append(
            {
                "source": f"openreview-{api_used}",
                "title": title,
                "authors": authors[:6] if isinstance(authors, list) else [],
                "year": year,
                "venue": str(venue),
                "tier": tier,
                "url": f"https://openreview.net/forum?id={forum}" if forum else "",
                "pdf_url": f"https://openreview.net/pdf?id={forum}" if forum else "",
                "abstract_snippet": abstract[:400],
            }
        )
        if len(results) >= limit:
            break
    return results


def search_semanticscholar(query: str, limit: int) -> list[dict[str, Any]]:
    fields = "title,authors,year,venue,citationCount,influentialCitationCount,openAccessPdf,url,tldr,abstract"
    params = urllib.parse.urlencode({"query": query, "limit": limit, "fields": fields})
    data = _http_get_json(f"https://api.semanticscholar.org/graph/v1/paper/search?{params}")
    results: list[dict[str, Any]] = []
    for item in data.get("data", [])[:limit]:
        oa = item.get("openAccessPdf") or {}
        tldr = (item.get("tldr") or {}).get("text") or ""
        abstract = _clean_ws(tldr or item.get("abstract") or "")
        venue = item.get("venue") or "Unverified Venue"
        results.append(
            {
                "source": "semanticscholar",
                "title": _clean_ws(item.get("title")),
                "authors": [a.get("name", "") for a in (item.get("authors") or [])[:6]],
                "year": str(item.get("year") or ""),
                "venue": venue,
                "citation_count": item.get("citationCount"),
                "influential_citations": item.get("influentialCitationCount"),
                "url": item.get("url") or "",
                "pdf_url": oa.get("url") or "",
                "abstract_snippet": abstract[:400],
            }
        )
    return results


def search_openalex(query: str, limit: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({"search": query, "per-page": limit})
    data = _http_get_json(f"https://api.openalex.org/works?{params}")
    results: list[dict[str, Any]] = []
    for work in data.get("results", [])[:limit]:
        loc = work.get("primary_location") or {}
        src = loc.get("source") or {}
        oa = work.get("open_access") or {}
        authors = [
            (a.get("author") or {}).get("display_name", "")
            for a in (work.get("authorships") or [])[:6]
        ]
        results.append(
            {
                "source": "openalex",
                "title": _clean_ws(work.get("title")),
                "authors": [a for a in authors if a],
                "year": str(work.get("publication_year") or ""),
                "venue": src.get("display_name") or "Unknown Venue",
                "citation_count": work.get("cited_by_count"),
                "url": work.get("doi") or work.get("id") or "",
                "pdf_url": oa.get("oa_url") or loc.get("pdf_url") or "",
                "abstract_snippet": "",
            }
        )
    return results


def search_dblp(query: str, limit: int) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode({"q": query, "h": limit, "format": "json"})
    raw = _http_get(f"https://dblp.org/search/publ/api?{params}").decode("utf-8", errors="replace")
    if raw.lstrip().startswith("<"):
        raise RuntimeError(
            "DBLP returned an HTML/anti-bot response instead of JSON; use openalex, semanticscholar, or search_web."
        )
    data = json.loads(raw)
    hits = ((data.get("result") or {}).get("hits") or {}).get("hit") or []
    results: list[dict[str, Any]] = []
    for hit in hits[:limit]:
        info = hit.get("info") or {}
        raw_authors = (info.get("authors") or {}).get("author") or []
        if isinstance(raw_authors, dict):
            raw_authors = [raw_authors]
        authors = [
            a.get("text", "") if isinstance(a, dict) else str(a)
            for a in raw_authors[:6]
        ]
        results.append(
            {
                "source": "dblp",
                "title": _clean_ws(info.get("title")),
                "authors": authors,
                "year": str(info.get("year") or ""),
                "venue": str(info.get("venue") or "DBLP Entry"),
                "pub_type": str(info.get("type") or ""),
                "url": str(info.get("ee") or info.get("url") or ""),
                "pdf_url": "",
                "abstract_snippet": "",
            }
        )
    return results


SEARCHERS = {
    "arxiv": search_arxiv,
    "openreview": search_openreview,
    "semanticscholar": search_semanticscholar,
    "openalex": search_openalex,
    "dblp": search_dblp,
}


def format_markdown(items: list[dict[str, Any]]) -> str:
    if not items:
        return "No results returned."
    lines: list[str] = []
    for idx, item in enumerate(items, 1):
        authors = ", ".join(item.get("authors") or []) or "Unknown"
        cites = item.get("citation_count")
        cite_str = f" | Citations: {cites}" if cites is not None else ""
        lines.append(
            f"{idx}. **{item.get('title', 'Untitled')}** "
            f"({authors}; {item.get('year', '?')}; {item.get('venue', '')}{cite_str})"
        )
        if item.get("url"):
            lines.append(f"   - URL: {item['url']}")
        if item.get("pdf_url") and item["pdf_url"] != item.get("url"):
            lines.append(f"   - PDF/OA: {item['pdf_url']}")
        if item.get("abstract_snippet"):
            lines.append(f"   - Snippet: {item['abstract_snippet']}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Search public academic AI literature APIs.")
    parser.add_argument("--source", required=True, choices=sorted(SEARCHERS.keys()))
    parser.add_argument("--query", required=True, help="Search keywords or exact title")
    parser.add_argument("--limit", type=int, default=8, help="Maximum results (1-25)")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()

    limit = max(1, min(25, args.limit))
    try:
        items = SEARCHERS[args.source](args.query, limit)
    except Exception as exc:
        print(json.dumps({"error": str(exc), "source": args.source, "query": args.query}), file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(items, indent=2, ensure_ascii=False))
    else:
        print(format_markdown(items))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
