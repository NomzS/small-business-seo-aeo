# Example Conversation 2: Small B2B Firm Asking About AEO, `llms.txt`, and AI Crawlers

> **Note:** This example uses a **clearly fictional business** (*North Harbor Bookkeeping Ltd.*, `example-northharbor-books.example`) to illustrate how the `small-business-seo-aeo` skill handles AI-search hype, `robots.txt` crawler rules, and honest measurement.

---

## User Prompt

> We are a 4-person remote B2B bookkeeping firm (`example-northharbor-books.example`) serving small ecommerce stores. A consultant told us we must add `/llms.txt`, put `FAQPage` schema on every page so we get big FAQ boxes on Google, and add a hidden note for ChatGPT on our homepage. We also want to appear in ChatGPT Search, Perplexity, and Google AI Overviews, but we'd rather not let AI companies scrape our articles for model training. What's true and what should we actually do?

---

## Expected Assistant Response Style

### Bottom Line

Skip the hidden prompt immediately (it violates Google's spam policy), do not expect `FAQPage` schema to create Google FAQ accordions, and treat `/llms.txt` as optional low-priority work. Visibility in Google AI Overviews, ChatGPT Search, Claude Search, Perplexity, and Bing Copilot comes from **crawlable HTML, clean `robots.txt` rules that allow AI search bots while optionally blocking training bots, clear answers to specific buyer questions, and free monitoring in Search Console and Bing Webmaster Tools**.

---

### Fix First (Do This Week)

1. **Configure `robots.txt` to allow AI search bots and block AI training bots**
   - **Why:** OpenAI, Anthropic, and Google separate search/citation access from foundation-model training ([OpenAI crawler docs](https://platform.openai.com/docs/bots), [Anthropic crawler policy](https://support.anthropic.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler), [Google-Extended docs](https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers), [Perplexity bot docs](https://docs.perplexity.ai/guides/bots)). Blocking `Google-Extended`, `GPTBot`, and `ClaudeBot` opts out of training without removing you from Google Search, Google AI Overviews, or ChatGPT/Claude search citations.
   - **How:** Update `/robots.txt` with rules like:
     ```text
     User-agent: OAI-SearchBot
     Allow: /

     User-agent: Claude-SearchBot
     Allow: /

     User-agent: PerplexityBot
     Allow: /

     User-agent: GPTBot
     Disallow: /

     User-agent: ClaudeBot
     Disallow: /

     User-agent: Google-Extended
     Disallow: /

     Sitemap: https://example-northharbor-books.example/sitemap.xml
     ```
     Also check your CDN/firewall (for example, Cloudflare) so it is not silently blocking `OAI-SearchBot`, `Claude-SearchBot`, or `PerplexityBot`.
   - **Time:** `15 min`

2. **Connect free Bing Webmaster Tools and check AI Performance**
   - **Why:** Bing powers Microsoft Copilot and offers a free **AI Performance** report showing which of your pages are cited in AI answers and which queries triggered them ([Bing Webmaster Blog](https://blogs.bing.com/webmaster/2026/2/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview/)).
   - **How:** Verify `example-northharbor-books.example` in Bing Webmaster Tools (you can import directly from Google Search Console), submit `sitemap.xml`, and enable IndexNow if your CMS supports it ([indexnow.org](https://www.indexnow.org/)).
   - **Time:** `15 min`

3. **Verify your core service copy is visible in raw HTML (not JavaScript-only)**
   - **Why:** Many AI crawlers do not reliably run heavy client-side JavaScript. If your pricing factors, ecommerce platforms supported (Shopify, WooCommerce), and service scope only render after JS loads, AI engines may miss them.
   - **How:** Run `python3 scripts/quick_audit.py https://example-northharbor-books.example` (or view page source in your browser) and confirm your main copy, `<h1>`, `<title>`, and `Organization` JSON-LD appear directly in the HTML.
   - **Time:** `10 min`

---

### Fix Next (Weeks 2–4)

4. **Structure your core service pages around direct buyer questions**
   - **Why:** Google's [AI features documentation](https://developers.google.com/search/docs/appearance/ai-features) confirms AI Overviews draw from standard search indexing and query fan-out — pages that answer specific questions clearly in the first 2–3 sentences under descriptive `<h2>` headings are easiest for both people and AI systems to quote accurately.
   - **How:** Create dedicated pages for each core offer (e.g., `/shopify-bookkeeping/`, `/ecommerce-sales-tax-reconciliation/`). Include a short visible FAQ section in plain HTML answering real client questions (pricing tiers, onboarding timeline, supported accounting software).
   - **Time:** `1–2 hours per page`

5. **Add one clean `Organization` JSON-LD block (not `LocalBusiness`)**
   - **Why:** Because you are a remote B2B firm with no walk-in office, `Organization` is the right Schema.org type to clarify your brand entity, website, contact info, and official profiles (`sameAs`) ([Google Organization structured data](https://developers.google.com/search/docs/appearance/structured-data/organization)).
   - **How:** Add one valid `Organization` JSON-LD script matching your visible footer/about details and test it in Google's [Rich Results Test](https://search.google.com/test/rich-results).
   - **Time:** `20 min`

6. **Build genuine industry mentions (not bought links)**
   - **Why:** An [Ahrefs study of 75,000 brands](https://ahrefs.com/blog/ai-overview-brand-correlation/) found branded web mentions correlated more strongly (`0.664`) with Google AI Overview presence than backlink count (`0.218`) — note this is **correlation, not proof of causation**, and was measured on larger domains (`DR > 40`), so treat it as a healthy directional signal rather than a guarantee.
   - **How:** Get listed in partner directories you genuinely qualify for (e.g., Xero/QuickBooks advisor directories, ecommerce agency partners) and publish one practical guide (such as an ecommerce month-end bookkeeping checklist) that partners and clients share naturally.
   - **Time:** `1–2 hours`

---

### Skip for Now (and Reject the Bad Advice)

- **Reject the hidden prompt for ChatGPT:** Hidden text intended to manipulate crawlers or models violates [Google's Spam Policies](https://developers.google.com/search/docs/essentials/spam-policies) and can damage your domain's search visibility.
- **Skip `FAQPage` schema expecting Google accordion boxes:** Since 2023, Google restricted FAQ rich results primarily to authoritative government and health websites ([Google Search Central Blog](https://developers.google.com/search/blog/2023/08/howto-faq-changes)). Keep the visible HTML FAQ for humans and AI retrieval, just don't pay extra for FAQ schema expecting Google dropdowns.
- **Skip `/llms.txt` for now:** Google explicitly states Google Search and AI Overviews do not use `/llms.txt`. It is harmless if you ever publish developer docs, but low priority for a bookkeeping firm.

---

### How to Check Progress (Monthly, 20 Min)

- **Google Search Console:** Compare last 28 days vs. previous 28 days for non-branded queries (e.g., *"Shopify bookkeeping"*, *"ecommerce bookkeeper"*).
- **Bing Webmaster Tools → AI Performance:** Check which pages are cited and what grounding queries appear.
- **Lead log:** Ask every new discovery-call lead *"How did you hear about us?"* — many B2B buyers copy a recommendation from ChatGPT or Perplexity and then type your brand name directly into Google.
