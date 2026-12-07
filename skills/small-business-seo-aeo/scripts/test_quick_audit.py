"""Offline unit tests for quick_audit.py (zero network calls)."""
from __future__ import annotations

import unittest

import quick_audit as qa

SAMPLE_HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Emergency Plumbing in Springfield | Example Valley Plumbing</title>
  <meta name="description" content="Licensed local plumbers in Springfield for drain cleaning, leak repair, and water heaters. Upfront pricing and same-day callbacks.">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://example.com/">
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {"@type": "Plumber", "name": "Example Valley Plumbing"},
      {"@type": "WebSite", "url": "https://example.com/"}
    ]
  }
  </script>
</head>
<body>
  <header>
    <h1>Emergency Plumbing in Springfield</h1>
    <img src="/logo.png" alt="Example Valley Plumbing logo">
    <img src="/divider.svg" alt="">
    <img src="/van.jpg">
  </header>
  <main>
    <p>We repair burst pipes, clear blocked drains, and install water heaters across Springfield.</p>
  </main>
</body>
</html>
"""

SAMPLE_ROBOTS = """# Example robots.txt
User-agent: *
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Google-Extended
Disallow: /

Sitemap: https://example.com/sitemap.xml
"""

SAMPLE_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://example.com/</loc></url>
  <url><loc>https://example.com/drain-cleaning/</loc></url>
</urlset>
"""


class TestQuickAuditOffline(unittest.TestCase):
    def test_parse_html_extracts_core_fields(self) -> None:
        page = qa.parse_html(SAMPLE_HTML)
        self.assertEqual(page.html_lang, "en")
        self.assertEqual(page.title, "Emergency Plumbing in Springfield | Example Valley Plumbing")
        self.assertIn("Licensed local plumbers", page.meta_description)
        self.assertEqual(page.viewport, "width=device-width, initial-scale=1")
        self.assertEqual(page.canonical, "https://example.com/")
        self.assertEqual(page.h1s, ["Emergency Plumbing in Springfield"])
        self.assertEqual(len(page.json_ld_raw), 1)
        self.assertGreater(page.visible_word_count, 10)

    def test_json_ld_types_and_errors(self) -> None:
        page = qa.parse_html(SAMPLE_HTML)
        types, errors = qa.parse_json_ld_types(page.json_ld_raw)
        self.assertEqual(types, ["Plumber", "WebSite"])
        self.assertEqual(errors, [])

        bad_types, bad_errors = qa.parse_json_ld_types(["{not valid json"])
        self.assertEqual(bad_types, [])
        self.assertEqual(len(bad_errors), 1)

    def test_noindex_detection_meta_and_header(self) -> None:
        self.assertEqual(qa.detect_noindex(["robots: index, follow"], {}), [])
        meta_hit = qa.detect_noindex(["robots: noindex, nofollow"], {})
        self.assertEqual(len(meta_hit), 1)
        header_hit = qa.detect_noindex([], {"x-robots-tag": "noindex"})
        self.assertEqual(len(header_hit), 1)

    def test_robots_txt_ai_search_vs_training(self) -> None:
        groups, sitemaps = qa.parse_robots_txt(SAMPLE_ROBOTS)
        self.assertEqual(sitemaps, ["https://example.com/sitemap.xml"])
        self.assertEqual(qa.evaluate_bot_root_access(groups, "Googlebot")[0], "Allowed")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "OAI-SearchBot")[0], "Allowed")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "Claude-SearchBot")[0], "Allowed")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "PerplexityBot")[0], "Allowed")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "GPTBot")[0], "Blocked")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "ClaudeBot")[0], "Blocked")
        self.assertEqual(qa.evaluate_bot_root_access(groups, "Google-Extended")[0], "Blocked")

    def test_sitemap_xml_validation(self) -> None:
        valid, kind, count = qa.parse_sitemap_xml(SAMPLE_SITEMAP)
        self.assertTrue(valid)
        self.assertEqual(kind, "urlset")
        self.assertEqual(count, 2)

        bad_valid, _, _ = qa.parse_sitemap_xml("<html><body>Not XML</body></html>")
        self.assertFalse(bad_valid)

    def test_image_alt_ratio(self) -> None:
        page = qa.parse_html(SAMPLE_HTML)
        stats = qa.summarize_image_alts(page.images)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["with_nonempty_alt"], 1)
        self.assertEqual(stats["with_empty_alt"], 1)
        self.assertEqual(stats["missing_alt"], 1)
        self.assertEqual(stats["with_attr_pct"], 66.7)

    def test_render_markdown_report_offline(self) -> None:
        page = qa.parse_html(SAMPLE_HTML)
        homepage_res = qa.FetchResult(
            requested_url="https://example.com/",
            final_url="https://example.com/",
            status=200,
            headers={"content-type": "text/html; charset=utf-8"},
            body=SAMPLE_HTML,
            redirect_chain=[],
        )
        http_res = qa.FetchResult(
            requested_url="http://example.com/",
            final_url="http://example.com/",
            status=301,
            headers={"location": "https://example.com/"},
            body="",
            redirect_chain=[],
        )
        robots_res = qa.FetchResult(
            requested_url="https://example.com/robots.txt",
            final_url="https://example.com/robots.txt",
            status=200,
            headers={"content-type": "text/plain"},
            body=SAMPLE_ROBOTS,
            redirect_chain=[],
        )
        sitemap_res = qa.FetchResult(
            requested_url="https://example.com/sitemap.xml",
            final_url="https://example.com/sitemap.xml",
            status=200,
            headers={"content-type": "application/xml"},
            body=SAMPLE_SITEMAP,
            redirect_chain=[],
        )
        md = qa.render_markdown_report(
            target_domain="example.com",
            homepage_res=homepage_res,
            http_redirect_res=http_res,
            page=page,
            robots_res=robots_res,
            sitemap_res=sitemap_res,
            requests_used=4,
        )
        self.assertIn("# Quick SEO & AEO Audit: `example.com`", md)
        self.assertIn("`Plumber`", md)
        self.assertIn("`OAI-SearchBot`", md)
        self.assertIn("66.7%", md)
        self.assertIn("Valid XML", md)


if __name__ == "__main__":
    unittest.main()
