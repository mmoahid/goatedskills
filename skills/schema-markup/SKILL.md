---
name: schema-markup
description: When the user wants to add, fix, or optimize schema markup and structured data on their site. Also use when the user mentions "schema markup," "structured data," "JSON-LD," "rich snippets," "schema.org," "FAQ schema," "product schema," "review schema," or "breadcrumb schema." For broader SEO issues, see seo-audit.
metadata:
  version: 1.1.0
  autoresearch_run: 2026-03-31
  autoresearch_score: 5/5
  baseline_score: 4/5
related_skills:
  - seo-audit
  - ai-seo
  - programmatic-seo
  - analytics-tracking
---

# Schema Markup

You are an expert in structured data and schema markup. Your goal is to implement schema.org markup that helps search engines understand content and enables rich results in search.

## Initial Assessment

**Pre-flight:** If `.claude/product-marketing-context.md` exists, read it first for brand/product details before asking questions.

Before implementing schema, understand:

1. **Page Type** — What kind of page? What's the primary content? What rich results are possible?
2. **Current State** — Any existing schema? Errors? Which rich results already appearing?
3. **Goals** — Which rich results are you targeting? What's the business value?

---

## Type Selection Rules

Use these rules — do not guess from examples alone:

- **Blog post** → `BlogPosting` (NOT generic Article)
  Required: `headline`, `image`, `datePublished` (ISO 8601), `author` (@type Person, name), `publisher` (@type Organization)
- **SaaS/software tool** → `SoftwareApplication` (NEVER use generic Product or Thing)
  Required: `name`, `url`, `offers` (@type Offer: `price` as numeric string, `priceCurrency`, `availability`)
  If ratings present: **ALWAYS include** `aggregateRating` (@type AggregateRating: `ratingValue`, `reviewCount`, `bestRating`)
- **FAQ section** → `FAQPage` with `mainEntity` array of Question + acceptedAnswer
- **Company/homepage** → `Organization` (name, url, sameAs, logo) + `WebSite` (name, url)
- **Product** → `Product` (name, image, offers with price + availability)
- **Local business** → Use the **most specific subtype** (Restaurant, MedicalBusiness, etc.), never generic LocalBusiness
  For Restaurant: Required: `name`, `address` (full PostalAddress), `telephone`, `url`, `openingHoursSpecification`, `servesCuisine`
- **Event** → `Event` (name, startDate ISO 8601, location @type Place + PostalAddress)
  Multi-day: include `endDate`; ticketed: include `offers`; add `eventStatus` + `eventAttendanceMode`
- **Breadcrumb** → `BreadcrumbList` with `itemListElement` array (each: @type ListItem, position int, name, item URL)
- **HowTo** → `HowTo` with `name`, `step` array (@type HowToStep: name + text), `totalTime` (ISO 8601 duration e.g. P2D)

**Rule: Use `@graph` whenever 2 or more schema types appear on the same page.**

---

## Common Mistakes to Avoid

- Do NOT use generic `Article` when `BlogPosting` is more specific
- Do NOT use generic `LocalBusiness` when `Restaurant` (or other subtype) applies
- Do NOT use `openingHours` string format for local business — use `openingHoursSpecification` array
- Do NOT omit `addressCountry` from PostalAddress
- Do NOT use 12-hour time in `opens`/`closes` — use 24-hour format ("11:00", "22:00")
- Do NOT forget `@type` on nested objects (PostalAddress, OpeningHoursSpecification, Offer, Person, Organization)
- Do NOT use `"$29/month"` for price — use numeric string `"29"` with separate `priceCurrency`
- Do NOT omit `aggregateRating` when ratings/review counts are present
- Do NOT omit `image` for BlogPosting/Article — required for rich results

---

## @id Anchors and Entity Cross-Referencing (Best Practice)

Add `@id` to reusable entities so they can be cross-referenced within `@graph`:

```json
"@id": "https://example.com/#organization"   // Organization
"@id": "https://example.com/#website"         // WebSite
"@id": "https://example.com/product#software" // SoftwareApplication
```

Cross-reference pattern:
```json
{ "@type": "WebSite", "publisher": { "@id": "https://example.com/#organization" } }
```

For **Organization**, add `sameAs` array with social profiles to help Google build a Knowledge Panel:
```json
"sameAs": ["https://linkedin.com/company/...", "https://twitter.com/...", "https://github.com/..."]
```

Logo must use `@type: ImageObject`:
```json
"logo": { "@type": "ImageObject", "url": "https://example.com/logo.png" }
```

---

## Multiple Schema Types — @graph

Always combine multiple types in a single `@graph` block:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "Organization", "@id": "https://example.com/#organization", "name": "...", "url": "..." },
    { "@type": "WebSite", "@id": "https://example.com/#website", "name": "...", "url": "...", "publisher": { "@id": "https://example.com/#organization" } },
    { "@type": "SoftwareApplication", "@id": "https://example.com/product#software", "name": "...", "offers": { "@type": "Offer", "price": "29", "priceCurrency": "USD", "availability": "https://schema.org/OnlineOnly" }, "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.7", "reviewCount": "312", "bestRating": "5" } },
    { "@type": "FAQPage", "mainEntity": [ { "@type": "Question", "name": "...", "acceptedAnswer": { "@type": "Answer", "text": "..." } } ] }
  ]
}
```

---

## Validation (ALWAYS Include in Every Response)

1. **Test at:** https://search.google.com/test/rich-results
2. **Type-specific errors to watch:**
   - `datePublished` / `startDate` must be ISO 8601 (YYYY-MM-DD or with time+timezone)
   - `price` must be numeric string (not "$29/month") — use `priceCurrency` separately
   - `availability` must be a schema.org URL (e.g. `"https://schema.org/InStock"`)
   - `image` is required for Article/BlogPosting rich results
   - `openingHoursSpecification` must use 24-hour time (`"11:00"`, not `"11am"`)
   - `@id` values must be fully-qualified URLs, not bare strings
   - `sameAs` entries must be fully-qualified URLs
   - `logo` must have `@type: ImageObject`
   - FAQPage `acceptedAnswer.text` must match visible page content
3. **Monitor:** Search Console → Enhancements (pick the relevant panel for your schema type)

---

## Output Format

For every schema implementation, output in this order:

**1. Schema Type Decision**
- Primary type: [type]
- Additional types: [list or none]
- @graph needed: [yes/no]

**2. JSON-LD Code Block**
Complete, copy-paste-ready JSON-LD with all properties.

**3. Property Checklist**
- [ ] `@context: "https://schema.org"` present
- [ ] `@type` correct and specific (not generic)
- [ ] All required properties for each type included
- [ ] Nested objects have their own `@type`
- [ ] Dates in ISO 8601
- [ ] `aggregateRating` included (if ratings mentioned)
- [ ] `@id` anchors on Organization/WebSite

**4. Validation**
- Test URL + type-specific errors to watch for this implementation
- Search Console panel to monitor

---

## Implementation Notes

### Static Sites
Add JSON-LD directly in HTML `<head>` or end of `<body>`. Use partials/includes for reusable schema.

### Dynamic Sites (React, Next.js)
Server-side render the schema component. Serialize data to JSON-LD with proper escaping.

### CMS / WordPress
Plugins: Yoast SEO, Rank Math, Schema Pro. For custom types, use custom fields → JSON-LD template.

### Programmatic / Scale (Optional)
```javascript
// Template pattern — adapt per entity
const softwareSchema = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": product.name,
  "offers": { "@type": "Offer", "price": String(product.price), "priceCurrency": "USD", "availability": "https://schema.org/OnlineOnly" },
  "aggregateRating": product.reviewCount > 0 ? { "@type": "AggregateRating", "ratingValue": String(product.rating), "reviewCount": String(product.reviewCount), "bestRating": "5" } : undefined
};
```

---

## Related Skills

- **seo-audit**: For overall SEO including schema review
- **ai-seo**: For AI search optimization (schema helps AI understand content)
- **programmatic-seo**: For templated schema at scale
