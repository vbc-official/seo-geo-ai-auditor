#!/usr/bin/env node
'use strict';

/**
 * schema_validator.js - Zero-dependency JSON-LD Schema.org validator for GEO/SEO.
 * Extracts <script type="application/ld+json"> blocks from local HTML or URLs
 * and validates required/recommended properties for AI search extraction.
 */

const fs = require('node:fs');
const path = require('node:path');

const SCHEMA_RULES = {
  Organization: {
    required: ['name', 'url'],
    recommended: ['logo', 'sameAs', 'contactPoint'],
  },
  FAQPage: {
    required: ['mainEntity'],
    recommended: [],
  },
  Article: {
    required: ['headline', 'author', 'datePublished'],
    recommended: ['dateModified', 'publisher', 'image'],
  },
  BlogPosting: {
    required: ['headline', 'author', 'datePublished'],
    recommended: ['dateModified', 'publisher', 'image'],
  },
  Product: {
    required: ['name', 'offers'],
    recommended: ['description', 'brand', 'aggregateRating'],
  },
  HowTo: {
    required: ['name', 'step'],
    recommended: ['description', 'totalTime'],
  },
};

function extractJsonLdBlocks(html) {
  const blocks = [];
  const re = /<script\b[^>]*type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi;
  let match;
  while ((match = re.exec(html)) !== null) {
    const raw = match[1].trim();
    if (raw) {
      blocks.push(raw);
    }
  }
  return blocks;
}

function normalizeEntities(parsed) {
  if (Array.isArray(parsed)) {
    return parsed.filter((item) => item && typeof item === 'object');
  }
  if (parsed && typeof parsed === 'object') {
    if (Array.isArray(parsed['@graph'])) {
      return parsed['@graph'].filter((item) => item && typeof item === 'object');
    }
    return [parsed];
  }
  return [];
}

function validateEntity(entity, blockIndex) {
  const errors = [];
  const warnings = [];

  const ctx = entity['@context'];
  if (!ctx || !String(ctx).includes('schema.org')) {
    warnings.push(`Block #${blockIndex}: missing or non-standard @context ("https://schema.org" expected).`);
  }

  const rawType = entity['@type'];
  const types = Array.isArray(rawType) ? rawType : rawType ? [rawType] : [];
  if (types.length === 0) {
    errors.push(`Block #${blockIndex}: missing @type.`);
    return { types: [], errors, warnings };
  }

  for (const typeName of types) {
    const rules = SCHEMA_RULES[typeName];
    if (!rules) {
      continue;
    }
    for (const field of rules.required) {
      if (entity[field] === undefined || entity[field] === null || entity[field] === '') {
        errors.push(`Block #${blockIndex} (${typeName}): missing required property "${field}".`);
      }
    }
    for (const field of rules.recommended) {
      if (entity[field] === undefined || entity[field] === null || entity[field] === '') {
        warnings.push(`Block #${blockIndex} (${typeName}): missing recommended GEO property "${field}".`);
      }
    }
    if (typeName === 'FAQPage' && Array.isArray(entity.mainEntity)) {
      if (entity.mainEntity.length === 0) {
        errors.push(`Block #${blockIndex} (FAQPage): mainEntity array is empty.`);
      }
      entity.mainEntity.forEach((q, idx) => {
        if (!q || !q.name || !q.acceptedAnswer || !q.acceptedAnswer.text) {
          errors.push(`Block #${blockIndex} (FAQPage): mainEntity[${idx}] requires "name" and "acceptedAnswer.text".`);
        }
      });
    }
  }

  return { types, errors, warnings };
}

async function loadInput(target) {
  if (target.startsWith('http://') || target.startsWith('https://')) {
    const res = await fetch(target, {
      headers: { 'User-Agent': 'seo-geo-ai-auditor/1.0' },
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} fetching ${target}`);
    }
    return await res.text();
  }
  const abs = path.resolve(target);
  if (!fs.existsSync(abs)) {
    throw new Error(`File not found: ${target}`);
  }
  return fs.readFileSync(abs, 'utf8');
}

async function main() {
  const args = process.argv.slice(2);
  const asJson = args.includes('--json');
  const target = args.find((a) => !a.startsWith('--'));

  if (!target) {
    console.error('Usage: node scripts/schema_validator.js <html-file-or-url> [--json]');
    process.exit(1);
  }

  let html;
  try {
    html = await loadInput(target);
  } catch (err) {
    console.error(`Error: ${err.message}`);
    process.exit(1);
  }

  const rawBlocks = extractJsonLdBlocks(html);
  const allErrors = [];
  const allWarnings = [];
  const detectedTypes = [];

  rawBlocks.forEach((raw, idx) => {
    const blockNum = idx + 1;
    let parsed;
    try {
      parsed = JSON.parse(raw);
    } catch (err) {
      allErrors.push(`Block #${blockNum}: invalid JSON (${err.message}).`);
      return;
    }

    const entities = normalizeEntities(parsed);
    if (entities.length === 0) {
      allErrors.push(`Block #${blockNum}: no valid JSON-LD entity object found.`);
      return;
    }

    for (const entity of entities) {
      const result = validateEntity(entity, blockNum);
      detectedTypes.push(...result.types);
      allErrors.push(...result.errors);
      allWarnings.push(...result.warnings);
    }
  });

  const summary = {
    target,
    blocks_found: rawBlocks.length,
    schema_types: Array.from(new Set(detectedTypes)),
    valid: rawBlocks.length > 0 && allErrors.length === 0,
    errors: allErrors,
    warnings: allWarnings,
  };

  if (asJson) {
    console.log(JSON.stringify(summary, null, 2));
  } else {
    console.log(`JSON-LD Schema Validation: ${target}`);
    console.log(`Blocks Found : ${summary.blocks_found}`);
    console.log(`Schema Types : ${summary.schema_types.join(', ') || 'none'}`);
    console.log(`Status       : ${summary.valid ? 'VALID' : 'INVALID'}`);
    if (allErrors.length > 0) {
      console.log('Errors:');
      allErrors.forEach((e) => console.log(`  - ${e}`));
    }
    if (allWarnings.length > 0) {
      console.log('Warnings:');
      allWarnings.forEach((w) => console.log(`  - ${w}`));
    }
  }

  process.exit(summary.valid ? 0 : 1);
}

main();
