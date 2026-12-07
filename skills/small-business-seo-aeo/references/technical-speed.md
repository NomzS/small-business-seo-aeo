# Technical Basics, Speed & Images

For small businesses, technical performance is mainly about one practical reality: **most local customers open your site on a phone on a cellular connection**, and Google evaluates your site based on its mobile version.

## Core Web Vitals Thresholds

Google measures real-world user experience with three **Core Web Vitals** metrics (evaluated at the 75th percentile of real page loads, separately for mobile and desktop):

| Metric | What It Measures (Plain English) | "Good" Threshold |
| --- | --- | --- |
| **LCP** (Largest Contentful Paint) | How fast the main image or headline appears on screen. | **≤ 2.5 seconds** |
| **INP** (Interaction to Next Paint) | How quickly the page responds when someone taps a button, menu, or form (replaced FID). | **≤ 200 milliseconds** |
| **CLS** (Cumulative Layout Shift) | Whether text or buttons jump around while the page finishes loading. | **≤ 0.1** |

*Note for small sites:* [PageSpeed Insights](https://pagespeed.web.dev/) shows both real-user data (CrUX, if your site has enough traffic) and a simulated lab test (Lighthouse). Many small-business websites do not have enough monthly visits for CrUX data yet — in that case, use the Lighthouse mobile test plus a real check on your own phone over mobile data.

## Mobile-First Indexing

Google uses **Googlebot Smartphone** as its primary crawler to index and rank pages:

- **Keep content equivalent:** Your mobile version should contain the same primary copy, headings, images (with `alt` text), links, structured data, and `meta robots` tags as desktop.
- **Set a proper viewport:** Include `<meta name="viewport" content="width=device-width, initial-scale=1">` so text scales cleanly without pinching or horizontal scrolling.
- **Make contact effortless on mobile:** Phone numbers should be tappable (`href="tel:..."`), buttons big enough for a thumb, and contact forms quick to submit.

## Images (The #1 Speed Culprit on Small-Business Sites)

Unresized photos straight from a smartphone camera (3–6 MB each) are the most common reason small-business websites feel slow.

1. **Resize before uploading:** Match the displayed width (for example, 1200–1600 px wide for a hero banner, 600–800 px for gallery thumbnails) rather than uploading 4000 px originals.
2. **Use modern formats:** Export or auto-convert images to **WebP** (or **AVIF**) so typical photos stay under ~100–250 KB.
3. **Always set `width` and `height`:** Reserves space before the image loads and prevents layout jumps (CLS).
4. **Do not lazy-load the hero image:** Keep `loading="lazy"` for below-the-fold gallery photos, **not** for the main top image (which is usually your LCP element).
5. **Write human `alt` text:** Briefly describe what is in each meaningful photo (helps screen-reader users and Google Images). Use empty `alt=""` on purely decorative icons. Use standard HTML `<img>` elements for important images rather than hiding them in CSS backgrounds.

## Basic Server Hygiene

- Enable HTTP compression (`gzip` or `Brotli`) and browser caching for static assets.
- Avoid long redirect chains (`http://` → `https://non-www` → `https://www` should collapse into a single hop).
- Keep CMS plugins/themes minimal — every unused chat widget, slider, and tracking script adds JavaScript that hurts INP on mid-range phones.

## Small-Business Self-Check (20 Minutes)

- [ ] Open your site on your phone **off Wi-Fi** (cellular data). Does the main message and phone button load fast and cleanly without sideways scrolling?
- [ ] Tap the phone number and submit a test inquiry through your own contact form.
- [ ] Run your homepage through [PageSpeed Insights](https://pagespeed.web.dev/) (Mobile tab) and note the top 2–3 flagged issues (usually oversized images or unused scripts).
- [ ] Check that every meaningful image has descriptive `alt` text (you can also check the `alt` ratio with `scripts/quick_audit.py`).

## Myth vs. Fact

| Myth | Fact (Primary Documentation) |
| --- | --- |
| You must score 100/100 in Lighthouse to rank on Google. | Lighthouse is a lab score, not a ranking factor. Passing Core Web Vitals thresholds and having a usable mobile site is enough; chasing the last 5 points rarely pays off compared to improving service pages and reviews. |
| FID (First Input Delay) is still a Core Web Vital. | INP (Interaction to Next Paint, ≤ 200 ms) officially replaced FID as the responsiveness Core Web Vital. |
| Hiding long text on mobile makes the page cleaner for SEO. | Under mobile-first indexing, content missing from the mobile HTML may not be indexed at all. |
| Stuffing keywords into image `alt` attributes boosts rankings. | Google explicitly discourages keyword stuffing in `alt` text; describe the image accurately for users. |

## Primary Sources

- [Web Vitals – web.dev](https://web.dev/articles/vitals)
- [Understanding Core Web Vitals and Google Search Results – Google Search Central](https://developers.google.com/search/docs/appearance/core-web-vitals)
- [Mobile-First Indexing Best Practices – Google Search Central](https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing)
- [Google Images SEO Best Practices – Google Search Central](https://developers.google.com/search/docs/appearance/google-images)
- [PageSpeed Insights – Google](https://pagespeed.web.dev/)
