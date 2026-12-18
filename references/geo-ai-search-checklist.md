# GEO and AI Search Readiness Checklist

This reference defines the audit criteria used by `seo-geo-ai-auditor` to evaluate pages for both classic search engines and generative AI answer engines (ChatGPT Search, Perplexity, Google AI Overviews, and Claude).

## 1. Classic Technical SEO (40 Points)

- **Title Tag (6 pts)**: Present, non-empty, ideal length 30-60 characters.
- **Meta Description (6 pts)**: Present, non-empty, ideal length 110-160 characters.
- **Canonical Link (5 pts)**: `<link rel="canonical" href="...">` present with an absolute HTTP(S) URL.
- **Social Metadata (5 pts)**: OpenGraph (`og:title`, `og:description`, `og:type`, `og:url`) and Twitter Card (`twitter:card`, `twitter:title`) tags present.
- **Heading Hierarchy (6 pts)**: Exactly one `<h1>`, logical `<h2>` and `<h3>` structure without skipped levels where possible.
- **Image Alt Coverage (5 pts)**: All `<img>` elements include descriptive `alt` attributes.
- **Link Hygiene (4 pts)**: Meaningful internal and external links present, descriptive anchor text.
- **Crawl Directives (3 pts)**: Valid `<meta name="robots">` (not accidentally `noindex` on indexable pages) plus live `robots.txt` and `sitemap.xml` availability when auditing a URL.

## 2. Generative Engine Optimization / GEO (60 Points)

### A. AI Crawler & `llms.txt` Readiness (15 pts)
- **`llms.txt` Discovery**: Site exposes `/llms.txt` (Markdown summary with H1, blockquote summary, and categorized links).
- **AI Crawler Policy in `robots.txt`**: Explicit rules for major AI search and training user-agents:
  - `GPTBot` (OpenAI training/crawling)
  - `OAI-SearchBot` (ChatGPT Search indexing)
  - `ClaudeBot` (Anthropic)
  - `PerplexityBot` (Perplexity AI)
  - `Google-Extended` (Google Gemini / AI Overviews opt-in/out control)

### B. Structured Data / JSON-LD Schema.org (15 pts)
- Valid `<script type="application/ld+json">` blocks with `@context: "https://schema.org"`.
- High-value entity and answer schemas:
  - `Organization` (brand identity, `url`, `logo`, `sameAs`, `contactPoint`)
  - `FAQPage` (explicit `Question` / `acceptedAnswer` pairs for direct extraction)
  - `Article` / `BlogPosting` (author, `datePublished`, `dateModified`)
  - `Product` (offers, price, availability, aggregateRating)
  - `HowTo` (ordered `step` items)

### C. Answer-First Content Structure (12 pts)
- Direct, concise definition or answer within the first 1-2 paragraphs under key headings (40-80 words).
- Question-style `<h2>` / `<h3>` headings that mirror natural-language prompts.
- Scannable lists and structured sections that LLMs can quote cleanly.

### D. Citable Statistics & Entity Clarity (10 pts)
- Quantitative facts (percentages, sample sizes, dates, benchmarks, currency/unit metrics) that make passages worth citing.
- Named entities (organizations, standards, products, authors) explicitly introduced rather than relying on ambiguous pronouns.

### E. E-E-A-T Signals (8 pts)
- Named author or reviewer (`<meta name="author">` or visible byline).
- Explicit publication or update date (`<time datetime="...">` or `dateModified`).
- Outbound citations to authoritative primary sources and visible contact/organization attribution.
