# Indexing & Crawl Basics

Before rewriting copy or adding blog posts, verify that search engines can actually access and index your pages. A single accidental setting can keep an entire small-business website invisible.

## 5-Minute Diagnosis (Do in This Order)

1. **Run a `site:` check (30 seconds):** Search `site:yourdomain.com` on Google (no space after the colon).
   - **Pages appear:** Your site is not completely blocked. If you cannot find yourself for service keywords, see `on-page.md` and `local-seo.md`.
   - **Zero results:** Either the domain is brand new or something is blocking Google. Continue below.
   - *Note:* Google states that `site:` is a quick snapshot, not a complete list of indexed URLs.
2. **Check how new the site is (1 minute):** Google recommends waiting at least one week after launching a new site or submitting a sitemap before assuming something is broken. Brand-new domains with no external links can take a few weeks.
3. **Check `robots.txt` (1 minute):** Visit `https://yourdomain.com/robots.txt`.
   - Under `User-agent: *`, look for `Disallow: /`. A single slash blocks crawlers from visiting the whole site.
   - Look for a `Sitemap:` line pointing to your XML sitemap.
4. **Check for `noindex` (2 minutes):**
   - In WordPress: go to **Settings → Reading** and verify **"Discourage search engines from indexing this site"** is **unchecked**.
   - In website builders (Wix, Squarespace, Webflow, Shopify): check site-wide and page-level SEO settings for any "Hide from search engines" toggle.
   - In page HTML (`View Source`): search for `noindex`. Also check HTTP response headers for `X-Robots-Tag: noindex` (the bundled `scripts/quick_audit.py` checks both).
5. **Check HTTPS and redirects (1 minute):**
   - Test `http://yourdomain.com`, `https://yourdomain.com`, `http://www.yourdomain.com`, and `https://www.yourdomain.com`.
   - All variants should land on **one** canonical `https://` address via permanent (`301` or `308`) redirects, returning HTTP `200` with no browser security warning.
6. **Confirm in Google Search Console (10–15 minutes):**
   - Verify your site in free [Google Search Console](https://search.google.com/search-console/about).
   - Submit your XML sitemap (usually `https://yourdomain.com/sitemap.xml`) under **Sitemaps**.
   - Paste your homepage and key service URLs into **URL Inspection** to see the exact index status, run **Test live URL**, and click **Request indexing** after fixing a blocker.
   - Check **Security & Manual Actions → Manual actions** once (especially if you bought a previously owned domain).

## Key Concepts Explained Simply

- **`robots.txt` vs. `noindex`:** `robots.txt` controls **crawling** (whether a bot may fetch a URL). `noindex` (meta tag or `X-Robots-Tag` header) controls **indexing** (whether a page may appear in search results). **Never block a `noindex` page in `robots.txt`** — if Googlebot cannot crawl the page, it cannot see the `noindex` directive.
- **Sitemaps (`sitemap.xml`):** A machine-readable list of your important pages. Include only canonical URLs that return HTTP `200` (exclude redirects, `404`s, and `noindex` pages).
- **Canonical tag (`<link rel="canonical">`):** Tells search engines which URL is the main version when duplicate URLs exist (for example, tracking parameters like `?utm_source=...`). Google treats it as a strong hint, not a strict command — keep redirects, internal links, and sitemaps consistent with it.
- **True `404` pages:** Non-existent URLs should return HTTP `404` (or `410`), not HTTP `200` with a "not found" message (which causes soft-404 errors).

## Myth vs. Fact

| Myth | Fact (Primary Documentation) |
| --- | --- |
| Putting `Disallow: /private-page` in `robots.txt` removes it from Google. | `robots.txt` blocks crawling, not indexing. If other pages link to that URL, Google can still index the URL without a snippet. Use `noindex` (while allowing crawling) or password protection. |
| Submitting `sitemap.xml` guarantees every page will be indexed. | Sitemaps help search engines discover URLs, especially on new sites, but Google does not guarantee indexing of every submitted URL. |
| `site:yourdomain.com` shows the exact number of indexed pages. | Google notes `site:` is only a sample view; use Google Search Console (**Pages** report and **URL Inspection**) for accurate diagnostics. |
| A `rel="canonical"` tag always overrides everything else. | Google treats `rel="canonical"` as a strong signal, but may choose a different canonical URL if redirects, internal links, or sitemaps contradict it. |

## Primary Sources

- [Google Search Essentials – Technical Requirements](https://developers.google.com/search/docs/essentials/technical)
- [`site:` Search Operator – Google Search Central](https://developers.google.com/search/docs/monitor-debug/search-operators/all-search-site)
- [Introduction to robots.txt – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Block Search Indexing with `noindex` – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- [Learn About Sitemaps – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview)
- [Consolidate Duplicate URLs (`rel="canonical"`) – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [Redirects and Google Search – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/301-redirects)
- [URL Inspection Tool – Google Search Console Help](https://support.google.com/webmasters/answer/9012289)
- [Why Is My Page Missing from Google Search? – Google Search Console Help](https://support.google.com/webmasters/answer/7474347)
