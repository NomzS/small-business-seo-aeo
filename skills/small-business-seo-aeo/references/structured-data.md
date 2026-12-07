# Structured Data (Schema / JSON-LD)

Structured data is a small block of machine-readable code — Google recommends **JSON-LD** (`<script type="application/ld+json">`) — that labels who your business is, how to contact you, and where you operate. Think of it as a clean business card for search engines and AI systems, not a magic ranking lever.

## What Small Businesses Actually Need

For most small businesses, **one clean, accurate JSON-LD block** on the homepage (and contact/location pages) is enough:

- **Local storefront or service-area business:** Use `LocalBusiness` — or a more specific Schema.org subtype if one fits (for example, `Plumber`, `Electrician`, `HVACBusiness`, `AutoRepair`, `Dentist`, `AccountingService`, `LegalService`).
- **Remote or small B2B company without a walk-in location:** Use `Organization`.

### Recommended Fields (Match Your Visible Page 1:1)

- `name` — real business name (identical to your website and Google Business Profile).
- `url` — canonical `https://` homepage URL.
- `telephone` — public business phone number.
- `address` — **only** if customers visit your address and it is visible on the page. If you are a home-based service-area business with a hidden address, omit the street address and use `areaServed` (city/region) instead.
- `openingHoursSpecification` — if you have set public hours shown on the page.
- `sameAs` — array of your official profile URLs (LinkedIn, Facebook, Instagram, etc.).

### Minimal Example (`LocalBusiness` — Fictional Business)

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Plumber",
  "name": "Example Valley Plumbing",
  "url": "https://example.com/",
  "telephone": "+1-555-0100",
  "areaServed": "Springfield Metro Area",
  "sameAs": [
    "https://www.facebook.com/examplevalleyplumbing"
  ]
}
</script>
```

## Important Limitations: What Google Actually Shows

1. **FAQ rich results (`FAQPage`) are restricted:** Since 2023, Google officially limited FAQ rich results in Search to well-known, authoritative **government and health** websites, and retired `HowTo` rich results.
   - *Takeaway:* Writing a clear, visible FAQ section in normal HTML is still very useful for human visitors and AI answer engines — just do **not** expect expandable FAQ dropdowns under your Google search result.
2. **No self-serving review stars:** Google does not display star ratings (`Review` / `AggregateRating` snippets) for `LocalBusiness` or `Organization` entities reviewing themselves on their own website.
3. **No guarantee of rich results:** Even valid, guideline-compliant structured data only makes a page *eligible* for supported features — Google decides per query whether to show them.
4. **Visible-content rule:** Everything in your JSON-LD must reflect content visible to human visitors on that same page. Hidden or misleading markup violates Google's structured data guidelines and can trigger a manual action.

## Small-Business Self-Check (10 Minutes)

- [ ] Test your homepage in Google's [Rich Results Test](https://search.google.com/test/rich-results) and the [Schema Markup Validator](https://validator.schema.org/).
- [ ] Confirm there are zero JSON syntax errors (broken JSON-LD is ignored).
- [ ] Verify that `name`, `telephone`, `url`, and `address`/`areaServed` match your visible page and Google Business Profile exactly.
- [ ] Remove duplicate/conflicting `LocalBusiness` blocks (common when two WordPress SEO plugins run at once).

## Myth vs. Fact

| Myth | Fact (Primary Documentation) |
| --- | --- |
| Adding `FAQPage` JSON-LD gives small businesses big accordion dropdowns in Google Search. | Google restricted FAQ rich results in 2023 primarily to authoritative government and health sites. |
| Adding Schema markup directly boosts Google rankings. | Google states structured data helps search engines understand page content and enables eligible rich results, rather than acting as a direct ranking boost. |
| Putting 5-star testimonials in `LocalBusiness` JSON-LD adds gold stars to your homepage result. | Google explicitly disallows self-serving review snippets for `LocalBusiness` and `Organization` entities. |
| More schema types on one page is always better. | One clean, accurate `LocalBusiness` or `Organization` block matching visible content beats cluttered or conflicting plugins. |

## Primary Sources

- [Local Business Structured Data – Google Search Central](https://developers.google.com/search/docs/appearance/structured-data/local-business)
- [Organization Structured Data – Google Search Central](https://developers.google.com/search/docs/appearance/structured-data/organization)
- [Explore the Search Gallery – Google Search Central](https://developers.google.com/search/docs/appearance/structured-data/search-gallery)
- [Changes to HowTo and FAQ Rich Results – Google Search Central Blog](https://developers.google.com/search/blog/2023/08/howto-faq-changes)
- [Schema.org – `LocalBusiness`](https://schema.org/LocalBusiness)
- [Schema.org – `Organization`](https://schema.org/Organization)
