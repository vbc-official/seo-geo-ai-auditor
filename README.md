# seo-geo-ai-auditor

## Overview / Tổng quan

Zero-dependency Technical SEO and Generative Engine Optimization (GEO) auditor for **ChatGPT Search**, **Perplexity**, **Google AI Overviews**, and **Claude**.
Bộ công cụ kiểm toán SEO kỹ thuật (Technical SEO) và Tối ưu hóa Công cụ Tạo sinh (GEO) không phụ thuộc thư viện ngoài, giúp đánh giá mức độ sẵn sàng cho **ChatGPT Search**, **Perplexity**, **Google AI Overviews** và **Claude**.

## Key Capabilities / Tính năng chính

1. **Classic Technical SEO Audit (40 pts) / Kiểm toán SEO Kỹ thuật (40 điểm)**:
   - `<title>` and `<meta name="description">` length and presence / Độ dài và sự hiện diện của thẻ `<title>` và `<meta name="description">`
   - Canonical URL, OpenGraph, and Twitter Card metadata / Kiểm tra Canonical URL, OpenGraph và Twitter Card
   - `H1`-`H3` heading hierarchy and image `alt` coverage / Cấu trúc thẻ tiêu đề `H1`-`H3` và tỷ lệ thuộc tính `alt` của ảnh
   - Internal/external link hygiene, `robots.txt`, and `sitemap.xml` checks / Kiểm tra liên kết nội bộ/ngoại bộ, `robots.txt` và `sitemap.xml`
2. **GEO / AI Search Readiness (60 pts) / Mức độ Sẵn sàng Tìm kiếm AI - GEO (60 điểm)**:
   - `/llms.txt` discovery and AI crawler rules (`GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`) / Phát hiện `/llms.txt` và quy tắc bot AI
   - JSON-LD Schema.org validation (`Organization`, `FAQPage`, `Product`, `Article`, `HowTo`) / Kiểm tra dữ liệu cấu trúc JSON-LD Schema.org
   - Answer-first paragraph density and question-style headings / Mật độ đoạn trả lời trực diện và tiêu đề dạng câu hỏi
   - Citable quantitative statistics, entity clarity, and E-E-A-T signals (author + `<time>` dates) / Số liệu định lượng dễ trích dẫn, độ rõ thực thể và tín hiệu E-E-A-T
3. **Snippet & Spec Generation / Tạo Snippet & Đặc tả Tự động**:
   - Auto-generate `llms.txt` and JSON-LD `Organization` / `FAQPage` snippets from existing HTML or site metadata / Tự động sinh `llms.txt` và đoạn mã JSON-LD từ HTML hoặc metadata có sẵn.

## Quick Start / Hướng dẫn nhanh

All scripts run with **zero external dependencies** on Python 3.12+, Node.js v26+, POSIX Bash, and Windows PowerShell.
Tất cả script chạy trực tiếp **không cần cài đặt thư viện ngoài** trên Python 3.12+, Node.js v26+, POSIX Bash và Windows PowerShell.

### 1. Score a Local HTML File or Live URL (Python) / Chấm điểm HTML hoặc URL trực tiếp
```bash
python scripts/seo_geo_audit.py templates/sample-page.html
python scripts/seo_geo_audit.py https://example.vn --json
```

### 2. Validate JSON-LD Schema.org Blocks (Node.js) / Kiểm tra JSON-LD Schema.org
```bash
node scripts/schema_validator.js templates/sample-page.html
```

### 3. Generate `llms.txt` and JSON-LD Snippets (TypeScript on Node 26) / Sinh `llms.txt` và JSON-LD
```bash
node scripts/llms_txt_generator.ts --html templates/sample-page.html
```

### 4. Run Full Pipeline (Bash / PowerShell) / Chạy toàn bộ quy trình kiểm toán
```bash
bash scripts/run_seo_geo.sh templates/sample-page.html
```
```powershell
.\scripts\Invoke-SeoGeoAudit.ps1 -Target .\templates\sample-page.html
```

## Repository Layout / Cấu trúc thư mục

- `scripts/seo_geo_audit.py`: HTML/URL SEO + GEO scorer (0-100) / Bộ chấm điểm SEO + GEO (0-100)
- `scripts/llms_txt_generator.ts`: Node 26 ESM TypeScript generator for `llms.txt` and JSON-LD / Trình tạo `llms.txt` và JSON-LD
- `scripts/schema_validator.js`: JSON-LD extractor and Schema.org validator / Trình trích xuất và kiểm tra Schema.org
- `scripts/run_seo_geo.sh`: POSIX Bash pipeline runner / Script chạy pipeline trên Bash
- `scripts/Invoke-SeoGeoAudit.ps1`: Windows PowerShell pipeline runner / Script chạy pipeline trên PowerShell
- `references/geo-ai-search-checklist.md`: Full 100-point scoring rubric / Bảng tiêu chí chấm điểm 100 điểm
- `references/llms-txt-and-schema-spec.md`: `llms.txt` and JSON-LD specification / Đặc tả `llms.txt` và JSON-LD
- `templates/sample-page.html`: Synthetic `example.vn` benchmark page / Trang HTML mẫu chuẩn
- `templates/llms-template.txt`: Reusable `llms.txt` starter template / Mẫu `llms.txt` tái sử dụng

## License / Giấy phép

MIT License (c) 2026 VBC

## VBC AI Skills Ecosystem / Hệ sinh thái AI Skill VBC
- Browse & install all **1,166+ VBC AI Skills** in one command via [vbc-skill-cli](https://github.com/vbc-official/vbc-skill-cli) (Tra cứu & cài đặt toàn bộ 1.166+ AI Skill VBC).
