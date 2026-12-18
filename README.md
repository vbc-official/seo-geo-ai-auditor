# seo-geo-ai-auditor

Zero-dependency Technical SEO and Generative Engine Optimization (GEO) auditor for **ChatGPT Search**, **Perplexity**, **Google AI Overviews**, and **Claude**.

## Key Capabilities

1. **Classic Technical SEO Audit (40 pts)**:
   - `<title>` and `<meta name="description">` length and presence
   - Canonical URL, OpenGraph, and Twitter Card metadata
   - `H1`-`H3` heading hierarchy and image `alt` coverage
   - Internal/external link hygiene, `robots.txt`, and `sitemap.xml` checks
2. **GEO / AI Search Readiness (60 pts)**:
   - `/llms.txt` discovery and AI crawler rules (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`)
   - JSON-LD Schema.org validation (`Organization`, `FAQPage`, `Product`, `Article`, `HowTo`)
   - Answer-first paragraph density and question-style headings
   - Citable quantitative statistics, entity clarity, and E-E-A-T signals (author + `<time>` dates)
3. **Snippet & Spec Generation**:
   - Auto-generate `llms.txt` and JSON-LD `Organization` / `FAQPage` snippets from existing HTML or site metadata.

## Quick Start

All scripts run with **zero external dependencies** on Python 3.12+, Node.js v26+, POSIX Bash, and Windows PowerShell.

### 1. Score a Local HTML File or Live URL (Python)
```bash
python scripts/seo_geo_audit.py templates/sample-page.html
python scripts/seo_geo_audit.py https://example.vn --json
```

### 2. Validate JSON-LD Schema.org Blocks (Node.js)
```bash
node scripts/schema_validator.js templates/sample-page.html
```

### 3. Generate `llms.txt` and JSON-LD Snippets (TypeScript on Node 26)
```bash
node scripts/llms_txt_generator.ts --html templates/sample-page.html
```

### 4. Run Full Pipeline (Bash / PowerShell)
```bash
bash scripts/run_seo_geo.sh templates/sample-page.html
```
```powershell
.\scripts\Invoke-SeoGeoAudit.ps1 -Target .\templates\sample-page.html
```

## Repository Layout

- `scripts/seo_geo_audit.py`: HTML/URL SEO + GEO scorer (0-100)
- `scripts/llms_txt_generator.ts`: Node 26 ESM TypeScript generator for `llms.txt` and JSON-LD
- `scripts/schema_validator.js`: JSON-LD extractor and Schema.org validator
- `scripts/run_seo_geo.sh`: POSIX Bash pipeline runner
- `scripts/Invoke-SeoGeoAudit.ps1`: Windows PowerShell pipeline runner
- `references/geo-ai-search-checklist.md`: Full 100-point scoring rubric
- `references/llms-txt-and-schema-spec.md`: `llms.txt` and JSON-LD specification
- `templates/sample-page.html`: Synthetic `example.vn` benchmark page
- `templates/llms-template.txt`: Reusable `llms.txt` starter template

## License

MIT License (c) 2026 VBC
