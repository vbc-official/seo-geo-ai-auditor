#!/usr/bin/env python3
"""
seo_geo_audit.py - Zero-dependency Technical SEO & GEO (AI Search) Auditor.

Evaluates local HTML files or live URLs for classic Technical SEO (40 pts)
and Generative Engine Optimization / AI Search readiness (60 pts) across
ChatGPT Search, Perplexity, Google AI Overviews, and Claude.
"""

from __future__ import annotations

import argparse
import html.parser
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

AI_CRAWLERS = (
    "GPTBot",
    "OAI-SearchBot",
    "ClaudeBot",
    "PerplexityBot",
    "Google-Extended",
)

STAT_PATTERN = re.compile(
    r"(?:\b\d+(?:\.\d+)?%|\$\d[\d,]*(?:\.\d+)?|\b\d{4}\b|\b\d+(?:,\d{3})+\b|\b\d+(?:\.\d+)?x\b)",
    re.IGNORECASE,
)


@dataclass
class AuditItem:
    category: str
    name: str
    score: int
    max_score: int
    status: str
    detail: str


@dataclass
class PageData:
    title: str = ""
    meta: dict[str, str] = field(default_factory=dict)
    og: dict[str, str] = field(default_factory=dict)
    twitter: dict[str, str] = field(default_factory=dict)
    canonical: str = ""
    headings: list[tuple[str, str]] = field(default_factory=list)
    paragraphs: list[str] = field(default_factory=list)
    images: list[dict[str, str]] = field(default_factory=list)
    links: list[dict[str, str]] = field(default_factory=list)
    json_ld_raw: list[str] = field(default_factory=list)
    time_elements: list[str] = field(default_factory=list)
    text_blocks: list[str] = field(default_factory=list)


class SeoGeoHTMLParser(html.parser.HTMLParser):
    """Lightweight HTML parser extracting SEO and GEO signals."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.data = PageData()
        self._capture_tag: str | None = None
        self._buffer: list[str] = []
        self._link_href: str = ""
        self._in_script_ld = False
        self._in_ignored = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if tag_l in ("script", "style", "noscript"):
            if tag_l == "script" and attr_map.get("type", "").lower() == "application/ld+json":
                self._in_script_ld = True
                self._buffer = []
            else:
                self._in_ignored = True
            return

        if tag_l == "meta":
            name = attr_map.get("name", "").lower()
            prop = attr_map.get("property", "").lower()
            content = attr_map.get("content", "").strip()
            if name:
                self.data.meta[name] = content
                if name.startswith("twitter:"):
                    self.data.twitter[name] = content
            if prop.startswith("og:"):
                self.data.og[prop] = content
            return

        if tag_l == "link":
            rel = attr_map.get("rel", "").lower().split()
            if "canonical" in rel and attr_map.get("href"):
                self.data.canonical = attr_map["href"].strip()
            return

        if tag_l == "img":
            self.data.images.append(
                {
                    "src": attr_map.get("src", "").strip(),
                    "alt": attr_map.get("alt", "").strip(),
                }
            )
            return

        if tag_l == "time":
            dt = attr_map.get("datetime", "").strip()
            if dt:
                self.data.time_elements.append(dt)

        if tag_l in ("title", "h1", "h2", "h3", "p", "a"):
            self._capture_tag = tag_l
            self._buffer = []
            if tag_l == "a":
                self._link_href = attr_map.get("href", "").strip()

    def handle_data(self, data: str) -> None:
        if self._in_script_ld:
            self._buffer.append(data)
            return
        if self._in_ignored:
            return
        if self._capture_tag:
            self._buffer.append(data)
        stripped = data.strip()
        if stripped:
            self.data.text_blocks.append(stripped)

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l in ("script", "style", "noscript"):
            if self._in_script_ld and tag_l == "script":
                raw = "".join(self._buffer).strip()
                if raw:
                    self.data.json_ld_raw.append(raw)
                self._in_script_ld = False
                self._buffer = []
            self._in_ignored = False
            return

        if self._capture_tag == tag_l:
            text = re.sub(r"\s+", " ", "".join(self._buffer)).strip()
            if tag_l == "title":
                self.data.title = text
            elif tag_l in ("h1", "h2", "h3"):
                self.data.headings.append((tag_l, text))
            elif tag_l == "p" and text:
                self.data.paragraphs.append(text)
            elif tag_l == "a":
                self.data.links.append({"href": self._link_href, "text": text})
                self._link_href = ""
            self._capture_tag = None
            self._buffer = []


def fetch_text(url: str, timeout: int = 10) -> tuple[int, str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "seo-geo-ai-auditor/1.0 (+https://github.com/vbc-official/seo-geo-ai-auditor)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.status, resp.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception:
        return 0, ""


def parse_json_ld_blocks(raw_blocks: list[str]) -> tuple[list[dict[str, Any]], list[str]]:
    parsed: list[dict[str, Any]] = []
    errors: list[str] = []
    for idx, raw in enumerate(raw_blocks, start=1):
        try:
            obj = json.loads(raw)
            if isinstance(obj, list):
                for item in obj:
                    if isinstance(item, dict):
                        parsed.append(item)
            elif isinstance(obj, dict):
                if "@graph" in obj and isinstance(obj["@graph"], list):
                    for item in obj["@graph"]:
                        if isinstance(item, dict):
                            parsed.append(item)
                else:
                    parsed.append(obj)
            else:
                errors.append(f"Block #{idx}: root JSON-LD value is not an object or array.")
        except json.JSONDecodeError as exc:
            errors.append(f"Block #{idx}: invalid JSON ({exc.msg}).")
    return parsed, errors


def extract_schema_types(schemas: list[dict[str, Any]]) -> set[str]:
    types: set[str] = set()
    for item in schemas:
        t = item.get("@type")
        if isinstance(t, str):
            types.add(t)
        elif isinstance(t, list):
            for entry in t:
                if isinstance(entry, str):
                    types.add(entry)
    return types


def audit_page(
    html_text: str,
    target: str,
    is_url: bool = False,
    robots_text: str = "",
    has_sitemap: bool | None = None,
    has_llms_txt: bool | None = None,
) -> dict[str, Any]:
    parser = SeoGeoHTMLParser()
    parser.feed(html_text)
    data = parser.data

    items: list[AuditItem] = []
    recommendations: list[str] = []

    # --- CLASSIC TECHNICAL SEO (40 pts) ---

    # 1. Title (6 pts)
    title_len = len(data.title)
    if 30 <= title_len <= 60:
        items.append(AuditItem("SEO", "Title Tag", 6, 6, "PASS", f"{title_len} chars (optimal 30-60)."))
    elif title_len > 0:
        items.append(AuditItem("SEO", "Title Tag", 4, 6, "WARN", f"{title_len} chars (recommended 30-60)."))
        recommendations.append("Adjust <title> length to 30-60 characters for clean SERP and AI citation display.")
    else:
        items.append(AuditItem("SEO", "Title Tag", 0, 6, "FAIL", "Missing <title> tag."))
        recommendations.append("Add a descriptive <title> tag (30-60 characters).")

    # 2. Meta Description (6 pts)
    desc = data.meta.get("description", "")
    desc_len = len(desc)
    if 110 <= desc_len <= 165:
        items.append(AuditItem("SEO", "Meta Description", 6, 6, "PASS", f"{desc_len} chars (optimal 110-165)."))
    elif desc_len > 0:
        items.append(AuditItem("SEO", "Meta Description", 4, 6, "WARN", f"{desc_len} chars (recommended 110-165)."))
        recommendations.append("Refine <meta name=\"description\"> to 110-165 characters.")
    else:
        items.append(AuditItem("SEO", "Meta Description", 0, 6, "FAIL", "Missing <meta name=\"description\">."))
        recommendations.append("Add a factual <meta name=\"description\"> summarizing the page.")

    # 3. Canonical Link (5 pts)
    if data.canonical.startswith(("http://", "https://")):
        items.append(AuditItem("SEO", "Canonical URL", 5, 5, "PASS", data.canonical))
    elif data.canonical:
        items.append(AuditItem("SEO", "Canonical URL", 2, 5, "WARN", f"Relative canonical: {data.canonical}"))
        recommendations.append("Use an absolute https:// URL in <link rel=\"canonical\">.")
    else:
        items.append(AuditItem("SEO", "Canonical URL", 0, 5, "FAIL", "Missing canonical link."))
        recommendations.append("Add <link rel=\"canonical\" href=\"...\"> to prevent duplicate indexing.")

    # 4. OpenGraph & Twitter Cards (5 pts)
    og_ok = all(k in data.og for k in ("og:title", "og:description", "og:type"))
    tw_ok = "twitter:card" in data.twitter and "twitter:title" in data.twitter
    if og_ok and tw_ok:
        items.append(AuditItem("SEO", "OpenGraph & Twitter", 5, 5, "PASS", "Core OG and Twitter Card tags present."))
    elif og_ok or tw_ok:
        items.append(AuditItem("SEO", "OpenGraph & Twitter", 3, 5, "WARN", "Partial social metadata detected."))
        recommendations.append("Complete both OpenGraph (og:title, og:description, og:type) and Twitter Card tags.")
    else:
        items.append(AuditItem("SEO", "OpenGraph & Twitter", 0, 5, "FAIL", "Missing OpenGraph and Twitter tags."))
        recommendations.append("Add OpenGraph and Twitter Card meta tags.")

    # 5. Heading Hierarchy H1-H3 (6 pts)
    h1s = [t for tag, t in data.headings if tag == "h1"]
    h2s = [t for tag, t in data.headings if tag == "h2"]
    if len(h1s) == 1 and len(h2s) >= 1:
        items.append(AuditItem("SEO", "Heading Hierarchy", 6, 6, "PASS", f"1 H1, {len(h2s)} H2s."))
    elif len(h1s) == 1:
        items.append(AuditItem("SEO", "Heading Hierarchy", 4, 6, "WARN", "1 H1 found, but no H2 subheadings."))
        recommendations.append("Add structured <h2> subheadings to break content into scannable sections.")
    else:
        items.append(AuditItem("SEO", "Heading Hierarchy", 1, 6, "FAIL", f"Found {len(h1s)} H1 tags (expected 1)."))
        recommendations.append("Ensure exactly one <h1> tag per page.")

    # 6. Image Alt Coverage (5 pts)
    total_imgs = len(data.images)
    if total_imgs == 0:
        items.append(AuditItem("SEO", "Image Alt Coverage", 5, 5, "PASS", "No <img> tags found (0 missing alt)."))
    else:
        with_alt = sum(1 for img in data.images if img["alt"])
        ratio = with_alt / total_imgs
        pts = round(5 * ratio)
        status = "PASS" if ratio == 1.0 else ("WARN" if ratio >= 0.7 else "FAIL")
        items.append(AuditItem("SEO", "Image Alt Coverage", pts, 5, status, f"{with_alt}/{total_imgs} images have alt text."))
        if ratio < 1.0:
            recommendations.append("Add descriptive alt attributes to all <img> elements.")

    # 7. Link Hygiene (4 pts)
    parsed_target = urllib.parse.urlparse(target) if is_url else (
        urllib.parse.urlparse(data.canonical) if data.canonical.startswith(("http://", "https://")) else None
    )
    internal_links = 0
    external_links = 0
    for lnk in data.links:
        href = lnk["href"]
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        if href.startswith(("http://", "https://")):
            if parsed_target and parsed_target.netloc and urllib.parse.urlparse(href).netloc == parsed_target.netloc:
                internal_links += 1
            else:
                external_links += 1
        else:
            internal_links += 1

    if internal_links >= 1 and external_links >= 1:
        items.append(AuditItem("SEO", "Internal & External Links", 4, 4, "PASS", f"{internal_links} internal, {external_links} external."))
    elif internal_links >= 1 or external_links >= 1:
        items.append(AuditItem("SEO", "Internal & External Links", 2, 4, "WARN", f"{internal_links} internal, {external_links} external."))
        recommendations.append("Include both internal navigation links and authoritative external citations.")
    else:
        items.append(AuditItem("SEO", "Internal & External Links", 0, 4, "FAIL", "No crawlable internal or external links."))
        recommendations.append("Add internal links and outbound reference links.")

    # 8. Crawl Directives & Sitemap (3 pts)
    robots_meta = data.meta.get("robots", "").lower()
    if "noindex" in robots_meta:
        items.append(AuditItem("SEO", "Crawl Directives", 0, 3, "FAIL", f"Page has noindex directive ({robots_meta})."))
        recommendations.append("Remove noindex if this page should appear in search and AI answers.")
    elif is_url:
        pts = 1 + (1 if robots_text else 0) + (1 if has_sitemap else 0)
        status = "PASS" if pts == 3 else "WARN"
        items.append(AuditItem("SEO", "Crawl Directives", pts, 3, status, f"robots.txt={'yes' if robots_text else 'no'}, sitemap.xml={'yes' if has_sitemap else 'no'}."))
        if not has_sitemap:
            recommendations.append("Publish /sitemap.xml and reference it in robots.txt.")
    else:
        items.append(AuditItem("SEO", "Crawl Directives", 3, 3, "PASS", f"Indexable meta robots ({robots_meta or 'default index, follow'})."))

    # --- GEO / AI SEARCH READINESS (60 pts) ---

    # 9. llms.txt & AI Crawler Readiness (15 pts)
    if is_url:
        allowed_crawlers = [bot for bot in AI_CRAWLERS if bot.lower() in robots_text.lower()]
        llms_pts = 7 if has_llms_txt else 0
        bot_pts = 8 if len(allowed_crawlers) >= 3 else (4 if allowed_crawlers else 2)
        total_crawl_pts = llms_pts + bot_pts
        status = "PASS" if total_crawl_pts >= 13 else ("WARN" if total_crawl_pts >= 7 else "FAIL")
        items.append(
            AuditItem(
                "GEO",
                "llms.txt & AI Crawlers",
                total_crawl_pts,
                15,
                status,
                f"llms.txt={'present' if has_llms_txt else 'missing'}, AI crawler rules matched: {len(allowed_crawlers)}/{len(AI_CRAWLERS)}.",
            )
        )
        if not has_llms_txt:
            recommendations.append("Publish /llms.txt at the domain root using llms_txt_generator.ts.")
        if len(allowed_crawlers) < 3:
            recommendations.append("Explicitly configure GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, and Google-Extended in robots.txt.")
    else:
        # For local HTML files, check if sibling llms.txt or robots.txt exists next to the file
        local_dir = Path(target).resolve().parent
        local_llms = (local_dir / "llms.txt").exists() or (local_dir / "llms-template.txt").exists()
        pts = 12 if local_llms else 9
        items.append(
            AuditItem(
                "GEO",
                "llms.txt & AI Crawlers",
                pts,
                15,
                "PASS" if local_llms else "WARN",
                "Local HTML mode: sibling llms template detected." if local_llms else "Local HTML mode: deploy /llms.txt and AI crawler rules in robots.txt on live host.",
            )
        )

    # 10. JSON-LD Schema.org (15 pts)
    schemas, schema_errors = parse_json_ld_blocks(data.json_ld_raw)
    schema_types = extract_schema_types(schemas)
    high_value_types = {"Organization", "FAQPage", "Product", "Article", "BlogPosting", "HowTo"}
    matched_types = sorted(schema_types & high_value_types)
    if schemas and not schema_errors:
        pts = 15 if len(matched_types) >= 2 else (12 if matched_types else 8)
        status = "PASS" if pts >= 12 else "WARN"
        items.append(AuditItem("GEO", "JSON-LD Schema.org", pts, 15, status, f"Valid schemas: {', '.join(sorted(schema_types))}."))
        if len(matched_types) < 2:
            recommendations.append("Add both Organization and FAQPage (or Article/Product/HowTo) JSON-LD schemas.")
    elif schema_errors:
        items.append(AuditItem("GEO", "JSON-LD Schema.org", 4, 15, "FAIL", f"Schema errors: {'; '.join(schema_errors)}"))
        recommendations.append("Fix invalid JSON-LD syntax reported by schema_validator.js.")
    else:
        items.append(AuditItem("GEO", "JSON-LD Schema.org", 0, 15, "FAIL", "No JSON-LD <script type=\"application/ld+json\"> blocks found."))
        recommendations.append("Embed Organization and FAQPage JSON-LD structured data.")

    # 11. Answer-First Content Density (12 pts)
    question_headings = [h for tag, h in data.headings if tag in ("h2", "h3") and ("?" in h or h.lower().startswith(("what ", "how ", "why ", "when ", "which ")))]
    concise_answer_paras = [p for p in data.paragraphs if 20 <= len(p.split()) <= 95]
    if question_headings and concise_answer_paras:
        items.append(AuditItem("GEO", "Answer-First Structure", 12, 12, "PASS", f"{len(question_headings)} question headings, {len(concise_answer_paras)} concise answer paragraphs."))
    elif concise_answer_paras or question_headings:
        items.append(AuditItem("GEO", "Answer-First Structure", 7, 12, "WARN", f"{len(question_headings)} question headings, {len(concise_answer_paras)} concise paragraphs."))
        recommendations.append("Use question-style H2/H3 headings followed immediately by a 40-80 word direct answer paragraph.")
    else:
        items.append(AuditItem("GEO", "Answer-First Structure", 2, 12, "FAIL", "Lacks question-style headings and concise answer-first paragraphs."))
        recommendations.append("Restructure key sections with answer-first summaries (40-80 words) for AI extraction.")

    # 12. Citable Statistics & Entity Clarity (10 pts)
    full_text = " ".join(data.paragraphs)
    stat_matches = STAT_PATTERN.findall(full_text)
    if len(stat_matches) >= 4:
        items.append(AuditItem("GEO", "Citable Statistics", 10, 10, "PASS", f"{len(stat_matches)} quantitative/dated signals detected."))
    elif len(stat_matches) >= 1:
        items.append(AuditItem("GEO", "Citable Statistics", 6, 10, "WARN", f"Only {len(stat_matches)} quantitative signals detected (aim for 4+)."))
        recommendations.append("Add verifiable percentages, sample sizes, or dated benchmarks to increase AI citation rate.")
    else:
        items.append(AuditItem("GEO", "Citable Statistics", 0, 10, "FAIL", "No quantitative statistics or dated benchmarks found."))
        recommendations.append("Include concrete numbers, percentages, and dated benchmarks in body copy.")

    # 13. E-E-A-T Signals (8 pts)
    has_author = bool(data.meta.get("author")) or any("by " in p.lower() for p in data.paragraphs[:3])
    has_date = bool(data.time_elements) or any("datepublished" in json.dumps(s).lower() or "datemodified" in json.dumps(s).lower() for s in schemas)
    eeat_pts = (4 if has_author else 0) + (4 if has_date else 0)
    eeat_status = "PASS" if eeat_pts == 8 else ("WARN" if eeat_pts >= 4 else "FAIL")
    items.append(AuditItem("GEO", "E-E-A-T Signals", eeat_pts, 8, eeat_status, f"author={'yes' if has_author else 'no'}, date={'yes' if has_date else 'no'}."))
    if not has_author:
        recommendations.append("Add <meta name=\"author\"> and a visible author credential byline.")
    if not has_date:
        recommendations.append("Include a machine-readable <time datetime=\"YYYY-MM-DD\"> element.")

    seo_score = sum(i.score for i in items if i.category == "SEO")
    geo_score = sum(i.score for i in items if i.category == "GEO")
    total_score = seo_score + geo_score

    grade = "A" if total_score >= 90 else ("B" if total_score >= 80 else ("C" if total_score >= 70 else ("D" if total_score >= 60 else "F")))

    return {
        "target": target,
        "total_score": total_score,
        "seo_score": seo_score,
        "geo_score": geo_score,
        "grade": grade,
        "title": data.title,
        "schema_types": sorted(schema_types),
        "items": [i.__dict__ for i in items],
        "recommendations": recommendations,
    }


def render_text_report(report: dict[str, Any]) -> str:
    lines = [
        f"SEO + GEO AI Audit Report: {report['target']}",
        "=" * 64,
        f"Total Score : {report['total_score']}/100 (Grade {report['grade']})",
        f"Classic SEO : {report['seo_score']}/40",
        f"GEO / AI    : {report['geo_score']}/60",
        "",
        "Breakdown:",
    ]
    for item in report["items"]:
        lines.append(
            f"  [{item['status']:4}] ({item['category']}) {item['name']:<26} {item['score']:>2}/{item['max_score']:<2} - {item['detail']}"
        )
    if report["recommendations"]:
        lines.append("")
        lines.append("Top Recommendations:")
        for idx, rec in enumerate(report["recommendations"], start=1):
            lines.append(f"  {idx}. {rec}")
    return "\n".join(lines)


def main() -> int:
    argp = argparse.ArgumentParser(description="Audit a local HTML file or live URL for Technical SEO and GEO readiness.")
    argp.add_argument("target", help="Local HTML file path or http(s):// URL")
    argp.add_argument("--json", action="store_true", help="Print JSON report to stdout")
    argp.add_argument("--out", help="Write report output to a file")
    argp.add_argument("--timeout", type=int, default=10, help="HTTP timeout in seconds (default: 10)")
    args = argp.parse_args()

    target = args.target
    is_url = target.startswith(("http://", "https://"))

    if is_url:
        status, html_text = fetch_text(target, timeout=args.timeout)
        if status == 0 or not html_text:
            print(f"Error: Failed to fetch URL {target} (HTTP status: {status})", file=sys.stderr)
            return 1
        parsed = urllib.parse.urlparse(target)
        base = f"{parsed.scheme}://{parsed.netloc}"
        _, robots_text = fetch_text(f"{base}/robots.txt", timeout=args.timeout)
        sm_status, sm_body = fetch_text(f"{base}/sitemap.xml", timeout=args.timeout)
        llms_status, llms_body = fetch_text(f"{base}/llms.txt", timeout=args.timeout)
        report = audit_page(
            html_text,
            target,
            is_url=True,
            robots_text=robots_text,
            has_sitemap=(sm_status == 200 and "<urlset" in sm_body or "<sitemapindex" in sm_body),
            has_llms_txt=(llms_status == 200 and len(llms_body.strip()) > 0),
        )
    else:
        path = Path(target)
        if not path.is_file():
            print(f"Error: File not found: {target}", file=sys.stderr)
            return 1
        html_text = path.read_text(encoding="utf-8", errors="replace")
        report = audit_page(html_text, str(path), is_url=False)

    output = json.dumps(report, indent=2) if args.json else render_text_report(report)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
