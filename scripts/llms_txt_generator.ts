#!/usr/bin/env node
/**
 * llms_txt_generator.ts - Zero-dependency llms.txt & JSON-LD snippet generator.
 * Compatible with Node.js v26 native TypeScript type-stripping (ESM).
 */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

interface GeneratorOptions {
  htmlPath?: string;
  baseUrl: string;
  siteName: string;
  summary: string;
  outLlms?: string;
  outSchema?: string;
  asJson: boolean;
}

interface ExtractedLink {
  title: string;
  url: string;
}

interface FaqPair {
  question: string;
  answer: string;
}

function stripTags(raw: string): string {
  return raw.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
}

function extractMeta(html: string, nameOrProp: string): string {
  const re = new RegExp(
    `<meta[^>]+(?:name|property)=["']${nameOrProp}["'][^>]+content=["']([^"']+)["']`,
    'i'
  );
  const match = html.match(re);
  return match ? match[1].trim() : '';
}

function extractCanonical(html: string): string {
  const match = html.match(/<link[^>]+rel=["']canonical["'][^>]+href=["']([^"']+)["']/i);
  return match ? match[1].trim() : '';
}

function extractTitle(html: string): string {
  const match = html.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
  return match ? stripTags(match[1]) : '';
}

function extractInternalLinks(html: string, baseUrl: string): ExtractedLink[] {
  const links: ExtractedLink[] = [];
  const seen = new Set<string>();
  const re = /<a\s+[^>]*href=["']([^"']+)["'][^>]*>([\s\S]*?)<\/a>/gi;
  let m: RegExpExecArray | null;

  let baseHost = '';
  try {
    baseHost = new URL(baseUrl).host;
  } catch {
    baseHost = '';
  }

  while ((m = re.exec(html)) !== null) {
    const href = m[1].trim();
    const label = stripTags(m[2]);
    if (!href || !label || href.startsWith('#') || href.startsWith('mailto:') || href.startsWith('tel:')) {
      continue;
    }
    let resolved = href;
    if (href.startsWith('/')) {
      resolved = `${baseUrl.replace(/\/$/, '')}${href}`;
    }
    if (resolved.startsWith('http://') || resolved.startsWith('https://')) {
      try {
        const u = new URL(resolved);
        if (baseHost && u.host !== baseHost) {
          continue;
        }
      } catch {
        continue;
      }
    }
    if (!seen.has(resolved)) {
      seen.add(resolved);
      links.push({ title: label, url: resolved });
    }
  }
  return links.slice(0, 12);
}

function extractFaqPairs(html: string): FaqPair[] {
  const pairs: FaqPair[] = [];
  const re = /<h([23])[^>]*>((?:(?!<\/h\1>)[\s\S])*?\?)<\/h\1>\s*<p[^>]*>([\s\S]*?)<\/p>/gi;
  let m: RegExpExecArray | null;
  while ((m = re.exec(html)) !== null) {
    const question = stripTags(m[2]);
    const answer = stripTags(m[3]);
    if (question && answer) {
      pairs.push({ question, answer });
    }
  }
  return pairs;
}

function buildLlmsTxt(opts: GeneratorOptions, links: ExtractedLink[]): string {
  const base = opts.baseUrl.replace(/\/$/, '');
  const coreLinks =
    links.length > 0
      ? links.map((l) => `- [${l.title}](${l.url}): Primary resource on ${opts.siteName}.`).join('\n')
      : `- [Home](${base}/): Primary entry point and overview.\n- [Guides](${base}/guides): Technical documentation and benchmarks.`;

  return [
    `# ${opts.siteName}`,
    '',
    `> ${opts.summary}`,
    '',
    '## Core Documentation',
    coreLinks,
    '',
    '## Machine-Readable Endpoints',
    `- [Sitemap](${base}/sitemap.xml): Canonical URL index for crawlers.`,
    `- [Robots](${base}/robots.txt): Crawler access rules including AI search user-agents.`,
    '',
    '## Optional',
    `- [About](${base}/about): Organization details and editorial credentials.`,
    '',
  ].join('\n');
}

function buildJsonLdSnippets(opts: GeneratorOptions, faqs: FaqPair[]): Record<string, unknown>[] {
  const base = opts.baseUrl.replace(/\/$/, '');
  const orgSchema: Record<string, unknown> = {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    name: opts.siteName,
    url: base,
    logo: `${base}/assets/logo.png`,
  };

  const faqEntities =
    faqs.length > 0
      ? faqs
      : [
          {
            question: `What does ${opts.siteName} provide?`,
            answer: opts.summary,
          },
        ];

  const faqSchema: Record<string, unknown> = {
    '@context': 'https://schema.org',
    '@type': 'FAQPage',
    mainEntity: faqEntities.map((item) => ({
      '@type': 'Question',
      name: item.question,
      acceptedAnswer: {
        '@type': 'Answer',
        text: item.answer,
      },
    })),
  };

  return [orgSchema, faqSchema];
}

function parseArgs(argv: string[], defaultHtml: string): GeneratorOptions {
  const opts: GeneratorOptions = {
    htmlPath: defaultHtml,
    baseUrl: 'https://example.vn',
    siteName: 'Example Vietnam',
    summary: 'Verified technical guides, benchmarks, and structured documentation.',
    asJson: false,
  };

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--html' && argv[i + 1]) {
      opts.htmlPath = argv[++i];
    } else if (arg === '--url' && argv[i + 1]) {
      opts.baseUrl = argv[++i];
    } else if (arg === '--name' && argv[i + 1]) {
      opts.siteName = argv[++i];
    } else if (arg === '--summary' && argv[i + 1]) {
      opts.summary = argv[++i];
    } else if (arg === '--out-llms' && argv[i + 1]) {
      opts.outLlms = argv[++i];
    } else if (arg === '--out-schema' && argv[i + 1]) {
      opts.outSchema = argv[++i];
    } else if (arg === '--json') {
      opts.asJson = true;
    }
  }
  return opts;
}

function main(): void {
  const scriptDir = path.dirname(fileURLToPath(import.meta.url));
  const defaultHtml = path.resolve(scriptDir, '..', 'templates', 'sample-page.html');
  const opts = parseArgs(process.argv.slice(2), defaultHtml);

  let links: ExtractedLink[] = [];
  let faqs: FaqPair[] = [];

  if (opts.htmlPath && fs.existsSync(opts.htmlPath)) {
    const html = fs.readFileSync(opts.htmlPath, 'utf8');
    const canonical = extractCanonical(html);
    if (canonical && opts.baseUrl === 'https://example.vn') {
      try {
        const u = new URL(canonical);
        opts.baseUrl = `${u.protocol}//${u.host}`;
      } catch {
        // Keep default baseUrl
      }
    }
    const ogSite = extractMeta(html, 'og:site_name');
    const pageTitle = extractTitle(html);
    if (ogSite && opts.siteName === 'Example Vietnam') {
      opts.siteName = ogSite;
    } else if (pageTitle && opts.siteName === 'Example Vietnam') {
      opts.siteName = pageTitle;
    }
    const desc = extractMeta(html, 'description');
    if (desc && opts.summary === 'Verified technical guides, benchmarks, and structured documentation.') {
      opts.summary = desc;
    }
    links = extractInternalLinks(html, opts.baseUrl);
    faqs = extractFaqPairs(html);
  }

  const llmsTxt = buildLlmsTxt(opts, links);
  const schemas = buildJsonLdSnippets(opts, faqs);

  if (opts.outLlms) {
    fs.writeFileSync(opts.outLlms, llmsTxt, 'utf8');
  }
  if (opts.outSchema) {
    fs.writeFileSync(opts.outSchema, `${JSON.stringify(schemas, null, 2)}\n`, 'utf8');
  }

  if (opts.asJson) {
    console.log(JSON.stringify({ llms_txt: llmsTxt, json_ld: schemas }, null, 2));
    return;
  }

  if (!opts.outLlms && !opts.outSchema) {
    console.log('=== Generated llms.txt ===');
    console.log(llmsTxt);
    console.log('=== Generated JSON-LD Snippets ===');
    console.log(JSON.stringify(schemas, null, 2));
  }
}

main();
