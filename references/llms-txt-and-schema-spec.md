# llms.txt and JSON-LD Schema Specification

## 1. `llms.txt` Format Specification

`llms.txt` is a lightweight Markdown file hosted at the root of a website (`/llms.txt`) to help LLMs and AI search agents quickly understand a site's purpose and locate high-signal pages without parsing navigation chrome or JavaScript bundles.

### Required & Recommended Sections
1. **H1 Title**: `# Site Name`
2. **Blockquote Summary**: `> Concise 1-2 sentence description of the site, audience, and core offerings.`
3. **Categorized Link Lists (`## Section`)**:
   - Format each link as `- [Page Title](https://domain.tld/path): Brief factual description.`
4. **`## Optional` Section**:
   - Secondary pages (About, Changelog, Careers) that agents may skip when context windows are tight.

### Example
```markdown
# Example Vietnam

> Enterprise cloud architecture benchmarks, migration playbooks, and FinOps guides for Southeast Asia engineering teams.

## Core Documentation
- [Cloud Migration Guide 2026](https://example.vn/guides/cloud-migration-2026): Phased zero-downtime migration checklist and cost benchmarks.
- [Benchmarks](https://example.vn/benchmarks): Quarterly latency and infrastructure spend reports.

## Optional
- [About](https://example.vn/about): Team credentials and contact information.
```

## 2. Recommended JSON-LD Snippets for GEO

### Organization
```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Example Vietnam",
  "url": "https://example.vn",
  "logo": "https://example.vn/assets/logo.png",
  "sameAs": [
    "https://github.com/vbc-official/seo-geo-ai-auditor"
  ]
}
```

### FAQPage
```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is Generative Engine Optimization (GEO)?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "GEO is the practice of structuring web content, schema markup, and crawler access so AI answer engines like ChatGPT, Perplexity, and Google AI Overviews accurately retrieve and cite your pages."
      }
    }
  ]
}
```
