---
name: seo-geo-ai-auditor
description: >-
  Use when auditing HTML files or live URLs for Technical SEO and Generative Engine Optimization (GEO) readiness (ChatGPT, Perplexity, Google AI Overviews), validating JSON-LD Schema.org blocks, or generating llms.txt files | Kích hoạt khi kiểm toán SEO kỹ thuật và GEO cho HTML/URL, kiểm tra JSON-LD Schema.org hoặc tạo file llms.txt.
---

# SEO & GEO AI Auditor / Kiểm toán SEO Kỹ thuật & GEO AI

## Overview / Tổng quan

Audit local HTML files or live URLs for classic Technical SEO (40 points) and Generative Engine Optimization / AI Search readiness (60 points), validate JSON-LD Schema.org markup, and generate `llms.txt` and `FAQPage` / `Organization` snippets with zero external dependencies.
Kiểm toán file HTML nội bộ hoặc URL trực tuyến theo thang điểm SEO Kỹ thuật (40 điểm) và mức độ sẵn sàng cho AI Search / GEO (60 điểm), xác thực dữ liệu cấu trúc JSON-LD Schema.org và tạo nhanh file `llms.txt`, `FAQPage` / `Organization` mà không cần thư viện ngoài.

## Key Capabilities & When to Use / Tính năng chính & Khi nào sử dụng

- Auditing a webpage or HTML template for Google Search, ChatGPT Search, Perplexity, and Google AI Overviews visibility / Kiểm toán trang web hoặc mẫu HTML để tối ưu hiển thị trên Google Search, ChatGPT Search, Perplexity và Google AI Overviews.
- Checking `robots.txt` for AI crawler policies (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`) / Kiểm tra `robots.txt` cho các bot thu thập dữ liệu AI.
- Validating `<script type="application/ld+json">` Schema.org blocks (`Organization`, `FAQPage`, `Product`, `Article`, `HowTo`) / Kiểm tra và chuẩn hóa các khối Schema.org JSON-LD.
- Generating a domain-root `llms.txt` file and JSON-LD snippets from existing HTML / Tạo file `llms.txt` và snippet JSON-LD từ mã HTML hiện có.

## Quick Start & Workflow / Hướng dẫn nhanh & Quy trình thực hiện

1. **Run the 0-100 SEO + GEO Audit / Chạy kiểm toán SEO + GEO (0-100 điểm)**:
   - Python: `python scripts/seo_geo_audit.py <file-or-url> [--json]`
2. **Validate JSON-LD Structured Data / Kiểm tra dữ liệu cấu trúc JSON-LD**:
   - Node.js: `node scripts/schema_validator.js <file-or-url> [--json]`
3. **Generate `llms.txt` and JSON-LD Snippets / Tạo `llms.txt` và snippet JSON-LD**:
   - TypeScript (Node 26+): `node scripts/llms_txt_generator.ts --html <file> [--out-llms llms.txt] [--out-schema schema.json]`
4. **Run the Combined Pipeline / Chạy toàn bộ pipeline kiểm toán**:
   - POSIX Bash: `bash scripts/run_seo_geo.sh <file-or-url>`
   - Windows PowerShell: `.\scripts\Invoke-SeoGeoAudit.ps1 -Target <file-or-url>`

## References / Tài liệu tham khảo

- Scoring criteria / Tiêu chí chấm điểm: [geo-ai-search-checklist.md](references/geo-ai-search-checklist.md)
- Specification & templates / Đặc tả & mẫu: [llms-txt-and-schema-spec.md](references/llms-txt-and-schema-spec.md)
