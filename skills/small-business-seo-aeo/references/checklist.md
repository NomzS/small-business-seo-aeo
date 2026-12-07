# One-Page Small Business SEO & AEO Audit Checklist

Work through this list **from top to bottom**. Fixing Phase 1 blockers matters more than anything in Phase 3.

---

## Phase 1: Fix First — Blockers & Setup (~45–60 min)

- [ ] **Index check:** Search `site:yourdomain.com` on Google. Confirm your homepage and key pages appear (zero results on a site older than 2 weeks = investigate immediately).
- [ ] **No accidental blocks:** Check `yourdomain.com/robots.txt` (no `Disallow: /` under `User-agent: *`) and check page source / CMS settings for accidental `noindex`.
- [ ] **Single HTTPS version:** Confirm `http://`, `www`, and non-`www` all redirect (`301`/`308`) cleanly to one `https://` URL with a valid SSL certificate.
- [ ] **Mobile contact test:** Open your site on your phone **off Wi-Fi**. Confirm text is readable without zooming, no sideways scroll, phone number taps to call (`tel:`), and the contact form delivers a test message.
- [ ] **Connect free webmaster tools:** Verify your site in **Google Search Console** and **Bing Webmaster Tools**, submit `/sitemap.xml`, and inspect your homepage with **URL Inspection**.
- [ ] **Check Manual Actions:** Confirm **Google Search Console → Manual actions** says no issues detected.

## Phase 2: High-Leverage Foundations (~2–4 hours, spread over 2–4 weeks)

- [ ] **Google Business Profile basics:** Verify profile; use real business name (no keyword stuffing); pick the most specific primary category; hide residential address if you are a service-area business; add accurate hours, website link, and 5–10 real photos.
- [ ] **Honest review habit:** Share your official Google review link with **all** completed customers (no review gating, no incentives) and reply to every review weekly.
- [ ] **One page per core service:** Create dedicated pages with readable URLs for your top 3–5 services (no mass cloned city doorway pages). State clearly what you do, where you serve, how it works, pricing factors, and how to contact you.
- [ ] **Unique titles, H1, and descriptions:** Give each key page a unique `<title>` (`Service in City | Business Name`), one clear `<h1>`, and a helpful 1–2 sentence meta description.
- [ ] **Internal links:** Link to every core service page from your main menu/homepage with descriptive anchor text.
- [ ] **Heavy images & Core Web Vitals:** Resize oversized camera photos to WebP (~100–250 KB), add `width`/`height`, keep `loading="lazy"` off the hero image, add descriptive `alt` text, and check **PageSpeed Insights** (targets: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1).
- [ ] **Clean JSON-LD:** Add one valid `LocalBusiness` (or specific subtype) or `Organization` JSON-LD block matching visible page info 1:1. Verify in Google Rich Results Test.
- [ ] **AI search access:** Confirm `robots.txt` and CDN/firewall allow `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Googlebot`, and `Bingbot` (optionally block `GPTBot`, `ClaudeBot`, `Google-Extended` if opting out of training). Ensure core text is in raw HTML without requiring JS.

## Phase 3: Ongoing Habits & Real Growth (10 min/week + 20 min/month)

- [ ] **Consistent profiles & real partners:** Verify identical Name/Address-or-Area/Phone/URL on Bing Places, Apple Business Connect, local Chamber of Commerce, trade associations, and supplier directories.
- [ ] **One helpful resource:** Publish 1 genuinely useful guide or checklist customers ask about before buying, and link it internally to your service page.
- [ ] **Monthly review (20 min):** Compare 28-day (or year-over-year) non-branded clicks/impressions in GSC, calls/clicks in GBP, citations in Bing **AI Performance**, and **real calls/forms/booked jobs** in a simple log.

## Skip for Now (Low Return or Policy Risk)

- [ ] **Do not** buy link packages, join link-exchange networks, or send mass cold outreach emails without checking local anti-spam law.
- [ ] **Do not** chase 100/100 Lighthouse scores once mobile usability and Core Web Vitals pass.
- [ ] **Do not** prioritize `/llms.txt` or `FAQPage` JSON-LD expecting Google ranking boosts or FAQ accordions.
- [ ] **Do not** stuff city lists in footers or create dozens of near-identical town pages.
