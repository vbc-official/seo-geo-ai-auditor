---
name: seo-geo-ai-auditor
description: Use when auditing HTML files or live URLs for Technical SEO and Generative Engine Optimization (GEO) readiness for ChatGPT, Perplexity, and Google AI Overviews, validating JSON-LD Schema.org blocks, or generating llms.txt files.
---

# SEO & GEO AI Auditor

Audit local HTML files or live URLs for classic Technical SEO (40 points) and Generative Engine Optimization / AI Search readiness (60 points), validate JSON-LD Schema.org markup, and generate `llms.txt` and `FAQPage` / `Organization` snippets with zero external dependencies.

## When to Use

- Auditing a webpage or HTML template for Google Search, ChatGPT Search, Perplexity, and Google AI Overviews visibility.
- Checking `robots.txt` for AI crawler policies (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`).
- Validating `<script type="application/ld+json">` Schema.org blocks (`Organization`, `FAQPage`, `Product`, `Article`, `HowTo`).
- Generating a domain-root `llms.txt` file and JSON-LD snippets from existing HTML.

## Workflow

1. **Run the 0-100 SEO + GEO Audit**:
   - Python: `python scripts/seo_geo_audit.py <file-or-url> [--json]`
2. **Validate JSON-LD Structured Data**:
   - Node.js: `node scripts/schema_validator.js <file-or-url> [--json]`
3. **Generate `llms.txt` and JSON-LD Snippets**:
   - TypeScript (Node 26+): `node scripts/llms_txt_generator.ts --html <file> [--out-llms llms.txt] [--out-schema schema.json]`
4. **Run the Combined Pipeline**:
   - POSIX Bash: `bash scripts/run_seo_geo.sh <file-or-url>`
   - Windows PowerShell: `.\scripts\Invoke-SeoGeoAudit.ps1 -Target <file-or-url>`

## References

- Scoring criteria: [geo-ai-search-checklist.md](references/geo-ai-search-checklist.md)
- Specification & templates: [llms-txt-and-schema-spec.md](references/llms-txt-and-schema-spec.md)
