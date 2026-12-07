# Example Conversation 1: Local Service Business Missing from Google

> **Note:** This example uses a **clearly fictional business** (*Oakridge Drain & Plumbing, example-oakridge-plumbing.example*) to demonstrate the tone, structure, and level of honesty expected from the `small-business-seo-aeo` skill.

---

## User Prompt

> I launched a website for my small plumbing business (`example-oakridge-plumbing.example`) three months ago. I work from home and drive to customers around Madison. When I search "plumber Madison" on Google I'm nowhere to be found, and even typing my company name only brings up my Facebook page. An agency quoted me $800/month to build 200 directory backlinks and write weekly blog posts. What should I actually do first?

---

## Expected Assistant Response Style

### Bottom Line

If even searching your **business name** does not show your website after three months, stop before paying for backlinks or blog posts — there is almost certainly a basic indexing blocker (like an accidental `noindex` tag, a `robots.txt` block, or an unverified domain in Google Search Console). Fix indexing and your Google Business Profile setup first; those two steps are free and solve the root problem far faster than buying links. (No honest advisor can guarantee exact rankings or timelines, but getting indexed cleanly is a prerequisite for everything else.)

---

### Fix First (Do This Week)

1. **Check whether Google has indexed any page on your site**
   - **Why:** If Google has zero indexed pages, blog posts and backlinks cannot help yet ([Google `site:` operator docs](https://developers.google.com/search/docs/monitor-debug/search-operators/all-search-site)).
   - **How:** Type `site:example-oakridge-plumbing.example` into Google (no space after `site:`). If zero pages appear, check `https://example-oakridge-plumbing.example/robots.txt` for `Disallow: /`, and in your website editor/WordPress check **Settings → Reading** to make sure *"Discourage search engines from indexing this site"* is unchecked.
   - **Time:** `5–10 min`

2. **Connect free Google Search Console and inspect your homepage**
   - **Why:** Search Console's **URL Inspection** tool tells you the exact reason Google skipped your site (such as `noindex`, an SSL/redirect error, or a crawl block) and lets you submit your sitemap ([URL Inspection Tool docs](https://support.google.com/webmasters/answer/9012289)).
   - **How:** Verify your domain in [Google Search Console](https://search.google.com/search-console/about), submit `sitemap.xml` under **Sitemaps**, then paste your homepage URL into the top inspection bar. Once any blocker is removed, click **Test live URL** and **Request indexing**.
   - **Time:** `15–20 min`

3. **Set up or verify your Google Business Profile as a service-area business**
   - **Why:** For local searches like "plumber Madison," Google Maps results often appear above regular websites, and Google ranks them by relevance, distance, and prominence ([Google local ranking tips](https://support.google.com/business/answer/7091)).
   - **How:** Claim/verify your profile using your exact real business name (*Oakridge Drain & Plumbing* — do not add "Best 24/7 Plumber Madison" to the name, as that risks suspension). Pick **Plumber** as the primary category. Because you work from home and visit customers, enter your real address for verification, then turn **off** *"Show business address to customers"* and add your realistic service area around Madison ([GBP Guidelines](https://support.google.com/business/answer/3038177)). Link your `https://` website URL.
   - **Time:** `30–40 min`

---

### Fix Next (Weeks 2–4)

4. **Create separate pages for your 3–5 highest-value services**
   - **Why:** A single short "Services" page is hard to match against specific searches like drain cleaning or water heater repair ([Google SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)).
   - **How:** Build dedicated pages with clean URLs (e.g., `/drain-cleaning-madison/`, `/water-heater-repair-madison/`), unique `<title>` tags (`Drain Cleaning in Madison | Oakridge Drain & Plumbing`), clear scope/pricing factors, and a tappable phone number (`tel:`).
   - **Time:** `45–60 min per page`

5. **Start an honest, non-gated Google review routine**
   - **Why:** Genuine customer reviews strengthen local prominence and customer trust. Do **not** filter unhappy customers away from Google or offer discounts for reviews — both violate Google's [Fake Engagement policy](https://support.google.com/contributionpolicy/answer/7400114).
   - **How:** After every completed job, text or email the official review link from your Google Business Profile dashboard, and reply to every review once a week.
   - **Time:** `5–10 min/week`

---

### Skip for Now

- **Skip the $800/month "200 directory backlinks" package:** Mass low-quality directory links violate [Google's Link Spam Policy](https://developers.google.com/search/docs/essentials/spam-policies#link-spam) and are typically ignored or risky. Focus on real profiles (Google Business Profile, Bing Places, Apple Business Connect, local Chamber/trade association) instead.
- **Skip weekly blogging for now:** Dedicated service pages and a complete Business Profile will do much more for a local plumber first.

---

### How to Check Progress (in 4–8 Weeks)

- `site:example-oakridge-plumbing.example` shows your homepage and service pages with clear titles.
- In **Google Search Console → Performance**, compare the last 28 days vs. the previous 28 days and filter out your business name to see whether non-branded Madison service impressions are growing.
- Track real phone calls and form inquiries in a simple sheet (and ask callers *"How did you find us?"*).

---

### Copy-Paste Email If Someone Else Built Your Site

> **Subject:** Quick check on Google indexing for `example-oakridge-plumbing.example`
>
> Hi [Name],
>
> Our website isn't showing up in Google yet, even for our business name. Could you please check four quick things and reply with a screenshot of Google Search Console's URL Inspection for our homepage?
> 1. Confirm there is no `noindex` tag or "discourage search engines" setting active.
> 2. Confirm `/robots.txt` does not contain `Disallow: /` for `User-agent: *`.
> 3. Confirm `http://` and `www`/non-`www` all redirect (301) cleanly to one `https://` address with a valid SSL certificate.
> 4. Verify our domain in Google Search Console under `[your-google-email]` and submit `/sitemap.xml`.
>
> Thanks,  
> [Your Name]
