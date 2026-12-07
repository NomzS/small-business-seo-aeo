# Small Business SEO & AEO Skill for Claude

An open-source, plain-English **Agent Skill** that turns Claude into a practical, honest SEO and AI-search (AEO) advisor for small businesses — local trades, workshops, clinics, small offices, and small B2B companies.

No hype, no ranking guarantees, no paid-tool lock-in. Every recommendation is backed by primary documentation (Google Search Central, Google Business Profile Help, Bing Webmaster Tools, Schema.org, web.dev, OpenAI, Anthropic, and Perplexity crawler docs) and prioritized so a busy business owner knows what to fix first.

## What It Does

- **Diagnoses visibility problems in order** — checks indexing, crawlability, mobile basics, and Google Business Profile before suggesting content rewrites or link building.
- **Separates fact from SEO/AEO hype** — clearly distinguishes documented search behavior from myths (such as `llms.txt` claims, FAQ rich-result expectations, or `robots.txt` vs. `noindex`).
- **Outputs a prioritized action plan** — gives small-business owners a clear checklist with **Why / How / Time** estimates instead of vague essays.
- **Includes an optional passive audit script** (`scripts/quick_audit.py`) — a polite, standard-library Python 3 checker that inspects a single domain's homepage, `robots.txt`, and `sitemap.xml` and prints a Markdown report.

## Who It Is For

- Local service businesses (plumbers, electricians, HVAC, auto repair, salons, clinics, landscapers).
- Workshops, local studios, and small retail stores.
- Small professional offices and B2B firms (accountants, agencies, consultants, specialized contractors).
- Freelancers or developers helping small-business owners clean up search fundamentals without enterprise SEO budgets.

## Example Prompts

Once installed, ask Claude questions like:

1. *"My plumbing website doesn't show up on Google when I search my service and city. Walk me through a 15-minute diagnosis."*
2. *"Review my homepage and service page plan for a small accounting office in Bristol. What pages should I create first?"*
3. *"Run the quick audit script on `https://example.com` and give me a prioritized checklist of what to fix this week."*
4. *"How should I set up my Google Business Profile if I work from home and travel to customers?"*
5. *"An agency told me I need `llms.txt` and 50 city landing pages to show up in ChatGPT and Google AI Overviews. What's actually true?"*
6. *"Check our `robots.txt` rules for `OAI-SearchBot`, `GPTBot`, `ClaudeBot`, `Claude-SearchBot`, `PerplexityBot`, and `Google-Extended`. I want AI search citations without allowing model training."*
7. *"Write clean `LocalBusiness` JSON-LD for my dental clinic based on these visible website details, and tell me what Google will and won't show."*
8. *"Here are my last 28 days vs. previous 28 days from Google Search Console. What should I improve next month?"*

See full sample conversations (using clearly fictional businesses) in [`examples/`](examples/).

## Installation

### Option 1: Claude Code plugin (recommended)

In Claude Code, run:

```
/plugin install small-business-seo-aeo --marketplace NomzS/small-business-seo-aeo
```

On older Claude Code versions, use two steps:

```
/plugin marketplace add NomzS/small-business-seo-aeo
/plugin install small-business-seo-aeo@small-business-seo-aeo
```

### Option 2: Copy the skill folder (Claude Code)

**Personal (available in all projects):**

```bash
git clone https://github.com/NomzS/small-business-seo-aeo.git
mkdir -p ~/.claude/skills
cp -r small-business-seo-aeo/skills/small-business-seo-aeo ~/.claude/skills/small-business-seo-aeo
```

**Project-specific (shared with a repo):**

```bash
mkdir -p .claude/skills
cp -r path/to/small-business-seo-aeo/skills/small-business-seo-aeo .claude/skills/small-business-seo-aeo
```

Claude Code automatically discovers `~/.claude/skills/small-business-seo-aeo/SKILL.md` (and `.claude/skills/small-business-seo-aeo/SKILL.md`) via its frontmatter, or you can invoke it directly with `/small-business-seo-aeo`.

### Option 3: Claude.ai (ZIP Upload)

Custom Skills on `claude.ai` require a plan that supports Skills (Pro, Max, Team, or Enterprise) and **Code execution and file creation** enabled in your account settings.

1. Package the skill folder into a `.zip` file so `SKILL.md` is at the root of the archive (avoid double-nested folders):
   ```bash
   cd skills/small-business-seo-aeo
   zip -r ../../small-business-seo-aeo.zip SKILL.md references/ scripts/
   ```
2. Open [claude.ai](https://claude.ai) → **Settings** → **Capabilities** (or **Features** / **Customize**, depending on your current UI) → **Skills**.
3. Ensure **Code execution and file creation** is turned on.
4. Click **Upload skill** and select `small-business-seo-aeo.zip`.
5. Confirm the skill is toggled on, then start a chat with one of the example prompts above.

*(Note: Anthropic updates Claude.ai menu labels occasionally; check the official [Claude Agent Skills documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) if a setting moved.)*

## Optional Passive Audit Script

The skill bundles a zero-dependency Python 3 script at [`skills/small-business-seo-aeo/scripts/quick_audit.py`](skills/small-business-seo-aeo/scripts/quick_audit.py):

```bash
python3 skills/small-business-seo-aeo/scripts/quick_audit.py --help
python3 skills/small-business-seo-aeo/scripts/quick_audit.py https://example.com
```

- **Standard library only** (Python 3.9+ — no `pip install` required).
- **Strictly passive and polite:** single domain only, hard cap of 10 `GET` requests, 1-second delay between requests, custom `User-Agent: small-business-seo-aeo-skill/1.0`, blocks private/loopback IP ranges.
- **Checks:** HTTPS & redirect chain, HTTP status, `<title>` and meta description lengths, `<h1>`, mobile viewport, `noindex` (`meta` + `X-Robots-Tag`), `rel="canonical"`, JSON-LD types & syntax, `robots.txt` rules for search & AI crawlers, `sitemap.xml` presence/validity, and image `alt` ratio.

Run the offline unit tests (zero network calls):

```bash
python3 -m unittest discover -s small-business-seo-aeo/scripts -p "test_*.py" -v
```

## What This Skill Will NOT Do

- **Will not promise rankings or timelines** (no "#1 on Google in 30 days").
- **Will not recommend spam tactics** — no buying links, link-exchange networks, fake reviews, review gating, keyword stuffing, hidden AI prompts, or mass-generated doorway city pages.
- **Will not give legal advice** — when outreach or email marketing comes up, it flags that unsolicited commercial email is regulated in many jurisdictions (for example, EU ePrivacy rules) and tells you to verify local law.
- **Will not scrape Google search results** or run aggressive crawlers against websites.
- **Will not push paid SEO subscriptions** when free official tools (Google Search Console, Google Business Profile, Bing Webmaster Tools, PageSpeed Insights) are enough.

## Repository Layout

```text
.
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── README.md
├── LICENSE
├── examples/
│   ├── 01-local-plumber-not-in-google.md
│   └── 02-small-b2b-aeo-audit.md
└── skills/
    └── small-business-seo-aeo/
        ├── SKILL.md
        ├── references/
        │   ├── indexing-crawl.md
        │   ├── on-page.md
        │   ├── local-seo.md
        │   ├── technical-speed.md
        │   ├── structured-data.md
        │   ├── aeo-ai-search.md
        │   ├── links-mentions.md
        │   ├── measurement.md
        │   └── checklist.md
        └── scripts/
            ├── quick_audit.py
            └── test_quick_audit.py
```

## Contributing

Issues and pull requests are welcome! Please keep contributions aligned with the project principles:

1. **Primary sources only** for factual claims about search engines, crawlers, and policies (link directly to official documentation).
2. **Plain English** aimed at non-technical small-business owners globally (avoid region-locked advice unless clearly labeled as an example).
3. **Keep `SKILL.md` lean** (under ~300 lines) — put detailed checklists and explanations in `references/`.
4. **Keep `scripts/quick_audit.py` passive and dependency-free** (Python standard library only, with offline unit tests in `test_quick_audit.py`).

## License

MIT License — see [`LICENSE`](LICENSE).

## About

Built by [Widoczni Fachowcy](https://widocznifachowcy.pl).
