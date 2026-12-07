#!/usr/bin/env python3
"""Passive, polite SEO & AEO quick audit for a single small-business domain.

Uses Python 3 standard library only. Makes at most 10 GET requests to a single
domain with a minimum 1.0-second delay between requests, and outputs a Markdown
report covering homepage metadata, crawlability, AI crawler rules, sitemap, and
image alt-text coverage.
"""
from __future__ import annotations

import argparse
import dataclasses
import ipaddress
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

USER_AGENT = "small-business-seo-aeo-skill/1.0"
MAX_REQUESTS = 10
MIN_DELAY_SECONDS = 1.0
REQUEST_TIMEOUT_SECONDS = 12.0
MAX_BODY_BYTES = 1_500_000  # 1.5 MB cap per response
MAX_REDIRECTS = 5

SEARCH_BOTS = ("Googlebot", "Bingbot")
AI_SEARCH_BOTS = ("OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
AI_TRAINING_BOTS = ("GPTBot", "ClaudeBot", "Google-Extended")
ALL_CHECKED_BOTS = SEARCH_BOTS + AI_SEARCH_BOTS + AI_TRAINING_BOTS


@dataclasses.dataclass
class FetchResult:
    requested_url: str
    final_url: str
    status: Optional[int]
    headers: Dict[str, str]
    body: str
    redirect_chain: List[Tuple[int, str]]
    error: Optional[str] = None


@dataclasses.dataclass
class PageData:
    title: str = ""
    meta_description: str = ""
    viewport: str = ""
    canonical: str = ""
    html_lang: str = ""
    meta_robots: List[str] = dataclasses.field(default_factory=list)
    h1s: List[str] = dataclasses.field(default_factory=list)
    json_ld_raw: List[str] = dataclasses.field(default_factory=list)
    images: List[Dict[str, Optional[str]]] = dataclasses.field(default_factory=list)
    visible_word_count: int = 0


class SimpleHTMLAuditParser(HTMLParser):
    """Extract basic SEO and AEO metadata from raw HTML without external deps."""

    _SKIP_TEXT_TAGS = frozenset({"script", "style", "noscript", "template", "svg"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.data = PageData()
        self._in_title = False
        self._title_parts: List[str] = []
        self._in_h1 = False
        self._h1_parts: List[str] = []
        self._in_json_ld = False
        self._json_ld_parts: List[str] = []
        self._skip_depth = 0
        self._text_chunks: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag_l = tag.lower()
        attr_map: Dict[str, Optional[str]] = {k.lower(): v for k, v in attrs}

        if tag_l in self._SKIP_TEXT_TAGS:
            self._skip_depth += 1

        if tag_l == "html" and not self.data.html_lang:
            self.data.html_lang = (attr_map.get("lang") or "").strip()

        elif tag_l == "title":
            self._in_title = True
            self._title_parts = []

        elif tag_l == "h1":
            self._in_h1 = True
            self._h1_parts = []

        elif tag_l == "meta":
            name = (attr_map.get("name") or "").strip().lower()
            content = (attr_map.get("content") or "").strip()
            if name == "description" and not self.data.meta_description:
                self.data.meta_description = content
            elif name == "viewport" and not self.data.viewport:
                self.data.viewport = content
            elif name in ("robots", "googlebot") and content:
                self.data.meta_robots.append(f"{name}: {content}")

        elif tag_l == "link":
            rel_raw = (attr_map.get("rel") or "").lower().split()
            href = (attr_map.get("href") or "").strip()
            if "canonical" in rel_raw and href and not self.data.canonical:
                self.data.canonical = href

        elif tag_l == "script":
            script_type = (attr_map.get("type") or "").split(";", 1)[0].strip().lower()
            if script_type == "application/ld+json":
                self._in_json_ld = True
                self._json_ld_parts = []

        elif tag_l == "img":
            self.data.images.append(
                {
                    "src": attr_map.get("src"),
                    "alt": attr_map.get("alt"),  # None if missing, "" if empty
                }
            )

    def handle_endtag(self, tag: str) -> None:
        tag_l = tag.lower()
        if tag_l in self._SKIP_TEXT_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1

        if tag_l == "title" and self._in_title:
            self._in_title = False
            if not self.data.title:
                self.data.title = _normalize_ws("".join(self._title_parts))

        elif tag_l == "h1" and self._in_h1:
            self._in_h1 = False
            text = _normalize_ws("".join(self._h1_parts))
            if text:
                self.data.h1s.append(text)

        elif tag_l == "script" and self._in_json_ld:
            self._in_json_ld = False
            raw = "".join(self._json_ld_parts).strip()
            if raw:
                self.data.json_ld_raw.append(raw)

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_parts.append(data)
        if self._in_h1:
            self._h1_parts.append(data)
        if self._in_json_ld:
            self._json_ld_parts.append(data)
        if self._skip_depth == 0:
            self._text_chunks.append(data)

    def finalize(self) -> PageData:
        visible = _normalize_ws(" ".join(self._text_chunks))
        self.data.visible_word_count = len(re.findall(r"\S+", visible))
        return self.data


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse_html(html: str) -> PageData:
    parser = SimpleHTMLAuditParser()
    parser.feed(html)
    parser.close()
    return parser.finalize()


def parse_json_ld_types(raw_blocks: Sequence[str]) -> Tuple[List[str], List[str]]:
    """Return (unique_sorted_types, syntax_errors) across all JSON-LD blocks."""
    types: List[str] = []
    errors: List[str] = []

    def _collect(node: object) -> None:
        if isinstance(node, list):
            for item in node:
                _collect(item)
        elif isinstance(node, dict):
            node_type = node.get("@type")
            if isinstance(node_type, str) and node_type.strip():
                types.append(node_type.strip())
            elif isinstance(node_type, list):
                for item in node_type:
                    if isinstance(item, str) and item.strip():
                        types.append(item.strip())
            graph = node.get("@graph")
            if isinstance(graph, list):
                _collect(graph)

    for idx, block in enumerate(raw_blocks, start=1):
        try:
            parsed = json.loads(block)
        except json.JSONDecodeError as exc:
            errors.append(f"Block #{idx}: {exc.msg} (line {exc.lineno}, col {exc.colno})")
            continue
        _collect(parsed)

    return sorted(set(types)), errors


def detect_noindex(meta_robots: Sequence[str], headers: Dict[str, str]) -> List[str]:
    """Return all detected noindex signals from HTML meta tags and HTTP headers."""
    findings: List[str] = []
    for entry in meta_robots:
        if re.search(r"\bnoindex\b", entry, re.IGNORECASE):
            findings.append(f"HTML meta ({entry})")
    x_robots = headers.get("x-robots-tag", "")
    if x_robots and re.search(r"\bnoindex\b", x_robots, re.IGNORECASE):
        findings.append(f"HTTP header (X-Robots-Tag: {x_robots})")
    return findings


def parse_robots_txt(body: str) -> Tuple[Dict[str, List[Tuple[str, str]]], List[str]]:
    """Parse robots.txt into user-agent rule groups and declared Sitemap URLs."""
    groups: Dict[str, List[Tuple[str, str]]] = {}
    sitemaps: List[str] = []
    current_agents: List[str] = []
    saw_rule_in_group = False

    for raw_line in body.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key_l = key.lower()
        if key_l == "user-agent":
            if not value:
                continue
            if saw_rule_in_group:
                current_agents = []
                saw_rule_in_group = False
            agent_l = value.lower()
            current_agents.append(agent_l)
            groups.setdefault(agent_l, [])
        elif key_l in ("allow", "disallow") and current_agents:
            saw_rule_in_group = True
            for agent in current_agents:
                groups[agent].append((key_l, value))
        elif key_l == "sitemap" and value:
            sitemaps.append(value)

    return groups, sitemaps


def evaluate_bot_root_access(
    groups: Dict[str, List[Tuple[str, str]]], bot_name: str
) -> Tuple[str, str]:
    """Return (status, rule_source) for root path '/' access for a bot.

    Status is one of 'Allowed' or 'Blocked'. Follows standard longest-match
    precedence between explicit Allow/Disallow rules for '/' or '/*', with
    exact user-agent group taking precedence over '*'.
    """
    bot_l = bot_name.lower()
    if bot_l in groups:
        rules = groups[bot_l]
        source = f"User-agent: {bot_name}"
    elif "*" in groups:
        rules = groups["*"]
        source = "User-agent: *"
    else:
        return "Allowed", "No matching rule (default allow)"

    best_allow = -1
    best_disallow = -1
    for directive, path in rules:
        if path in ("/", "/*"):
            length = len(path)
            if directive == "allow":
                best_allow = max(best_allow, length)
            elif directive == "disallow":
                best_disallow = max(best_disallow, length)
        elif directive == "disallow" and path == "":
            # Empty Disallow explicitly allows everything.
            best_allow = max(best_allow, 0)

    if best_disallow > best_allow:
        return "Blocked", source
    return "Allowed", source


def parse_sitemap_xml(body: str) -> Tuple[bool, str, int]:
    """Validate XML sitemap. Returns (is_valid, kind_or_error, entry_count)."""
    cleaned = body.lstrip("\ufeff").strip()
    if not cleaned:
        return False, "Empty response", 0
    try:
        root = ET.fromstring(cleaned)
    except ET.ParseError as exc:
        return False, f"Invalid XML ({exc})", 0

    tag_name = root.tag.split("}", 1)[-1].lower()
    if tag_name == "urlset":
        count = sum(1 for child in root if child.tag.split("}", 1)[-1].lower() == "url")
        return True, "urlset", count
    if tag_name == "sitemapindex":
        count = sum(1 for child in root if child.tag.split("}", 1)[-1].lower() == "sitemap")
        return True, "sitemapindex", count
    return False, f"Unexpected root XML tag <{tag_name}>", 0


def summarize_image_alts(images: Sequence[Dict[str, Optional[str]]]) -> Dict[str, object]:
    total = len(images)
    with_nonempty = sum(1 for img in images if isinstance(img.get("alt"), str) and img["alt"].strip())
    with_empty = sum(1 for img in images if img.get("alt") == "")
    missing = sum(1 for img in images if img.get("alt") is None)
    with_attr = total - missing
    ratio_pct = round((with_attr / total) * 100, 1) if total else 100.0
    return {
        "total": total,
        "with_nonempty_alt": with_nonempty,
        "with_empty_alt": with_empty,
        "missing_alt": missing,
        "with_attr_pct": ratio_pct,
    }


def _strip_www(host: str) -> str:
    host_l = host.lower().rstrip(".")
    return host_l[4:] if host_l.startswith("www.") else host_l


def _is_same_site(host_a: str, host_b: str) -> bool:
    return _strip_www(host_a) == _strip_www(host_b)


def _validate_public_host(hostname: str) -> None:
    """Block non-public/loopback/private targets to prevent SSRF."""
    host = hostname.strip().lower().rstrip(".")
    if not host or host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        raise ValueError(f"Refusing non-public host: {hostname}")

    try:
        addr_infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve host '{hostname}': {exc}") from exc

    if not addr_infos:
        raise ValueError(f"No DNS records found for host '{hostname}'")

    for info in addr_infos:
        raw_ip = info[4][0]
        ip_obj = ipaddress.ip_address(raw_ip)
        if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped:
            ip_obj = ip_obj.ipv4_mapped
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
            or ip_obj.is_unspecified
        ):
            raise ValueError(f"Refusing non-public IP {ip_obj} for host '{hostname}'")


def normalize_target_url(raw_target: str) -> Tuple[str, str]:
    """Normalize CLI input into (https_homepage_url, hostname)."""
    target = raw_target.strip()
    if not target:
        raise ValueError("Target URL or domain cannot be empty.")
    if "://" not in target:
        target = "https://" + target
    parsed = urllib.parse.urlparse(target)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme}")
    if parsed.username or parsed.password:
        raise ValueError("URLs with embedded credentials are not allowed.")
    if not parsed.hostname:
        raise ValueError("Could not extract hostname from target.")
    host = parsed.hostname.lower().rstrip(".")
    path = parsed.path or "/"
    normalized = urllib.parse.urlunparse(("https", parsed.netloc.lower(), path, "", parsed.query, ""))
    return normalized, host


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class PoliteFetcher:
    """Single-domain passive HTTP GET client with hard request cap & delay."""

    def __init__(
        self,
        allowed_host: str,
        max_requests: int = MAX_REQUESTS,
        delay_seconds: float = MIN_DELAY_SECONDS,
        timeout_seconds: float = REQUEST_TIMEOUT_SECONDS,
    ) -> None:
        self.allowed_host = allowed_host.lower().rstrip(".")
        self.max_requests = max(1, min(max_requests, MAX_REQUESTS))
        self.delay_seconds = max(MIN_DELAY_SECONDS, delay_seconds)
        self.timeout_seconds = timeout_seconds
        self.requests_made = 0
        self._last_request_ts: Optional[float] = None
        self._opener = urllib.request.build_opener(_NoRedirectHandler())

    def _sleep_if_needed(self) -> None:
        if self._last_request_ts is not None:
            elapsed = time.monotonic() - self._last_request_ts
            remaining = self.delay_seconds - elapsed
            if remaining > 0:
                time.sleep(remaining)

    def _single_get(self, url: str) -> Tuple[Optional[int], Dict[str, str], str, Optional[str]]:
        if self.requests_made >= self.max_requests:
            return None, {}, "", f"Request budget exhausted ({self.max_requests} max)"

        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return None, {}, "", f"Invalid URL: {url}"
        if parsed.username or parsed.password:
            return None, {}, "", "Refusing URL with credentials"
        if not _is_same_site(parsed.hostname, self.allowed_host):
            return None, {}, "", f"Refusing off-domain request to {parsed.hostname}"

        try:
            _validate_public_host(parsed.hostname)
        except ValueError as exc:
            return None, {}, "", str(exc)

        self._sleep_if_needed()
        self.requests_made += 1
        self._last_request_ts = time.monotonic()

        req = urllib.request.Request(
            url,
            method="GET",
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/plain;q=0.8,*/*;q=0.5",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        try:
            with self._opener.open(req, timeout=self.timeout_seconds) as resp:
                status = getattr(resp, "status", resp.getcode())
                headers = {k.lower(): v for k, v in resp.headers.items()}
                raw_bytes = resp.read(MAX_BODY_BYTES)
                charset = resp.headers.get_content_charset() or "utf-8"
                body = raw_bytes.decode(charset, errors="replace")
                return int(status), headers, body, None
        except urllib.error.HTTPError as exc:
            headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
            raw_bytes = b""
            try:
                raw_bytes = exc.read(MAX_BODY_BYTES)
            except Exception:
                pass
            body = raw_bytes.decode("utf-8", errors="replace")
            return int(exc.code), headers, body, None
        except Exception as exc:
            return None, {}, "", str(exc)

    def fetch(self, url: str, follow_redirects: bool = True) -> FetchResult:
        current_url = url
        chain: List[Tuple[int, str]] = []

        for _ in range(MAX_REDIRECTS + 1):
            status, headers, body, error = self._single_get(current_url)
            if error is not None or status is None:
                return FetchResult(
                    requested_url=url,
                    final_url=current_url,
                    status=status,
                    headers=headers,
                    body=body,
                    redirect_chain=chain,
                    error=error,
                )

            if follow_redirects and status in (301, 302, 303, 307, 308):
                location = headers.get("location", "").strip()
                if not location:
                    return FetchResult(url, current_url, status, headers, body, chain, None)
                next_url = urllib.parse.urljoin(current_url, location)
                chain.append((status, current_url))
                next_host = (urllib.parse.urlparse(next_url).hostname or "").lower()
                if not _is_same_site(next_host, self.allowed_host):
                    return FetchResult(
                        requested_url=url,
                        final_url=next_url,
                        status=status,
                        headers=headers,
                        body="",
                        redirect_chain=chain,
                        error=f"Stopped at off-domain redirect to {next_url}",
                    )
                current_url = next_url
                continue

            return FetchResult(
                requested_url=url,
                final_url=current_url,
                status=status,
                headers=headers,
                body=body,
                redirect_chain=chain,
                error=None,
            )

        return FetchResult(
            requested_url=url,
            final_url=current_url,
            status=None,
            headers={},
            body="",
            redirect_chain=chain,
            error=f"Too many redirects (>{MAX_REDIRECTS})",
        )


def render_markdown_report(
    target_domain: str,
    homepage_res: FetchResult,
    http_redirect_res: Optional[FetchResult],
    page: PageData,
    robots_res: Optional[FetchResult],
    sitemap_res: Optional[FetchResult],
    requests_used: int,
) -> str:
    """Build a clean, plain-English Markdown audit report."""
    lines: List[str] = []
    lines.append(f"# Quick SEO & AEO Audit: `{target_domain}`")
    lines.append("")
    lines.append(
        f"_Passive check (`{USER_AGENT}`): {requests_used} GET request(s) made. "
        "This script checks raw HTML, `robots.txt`, and `sitemap.xml` only; it does not run JavaScript or Lighthouse._"
    )
    lines.append("")

    # 1. HTTPS, Status & Redirects
    lines.append("## 1. HTTPS, HTTP Status & Redirects")
    if homepage_res.error:
        lines.append(f"- **Homepage fetch error:** `{homepage_res.error}`")
    else:
        final_is_https = homepage_res.final_url.startswith("https://")
        status_note = "OK" if homepage_res.status == 200 else "Check status"
        lines.append(
            f"- **Final URL:** `{homepage_res.final_url}` (HTTPS: **{'Yes' if final_is_https else 'No'}**)"
        )
        lines.append(f"- **HTTP status:** `{homepage_res.status}` ({status_note})")
        if homepage_res.redirect_chain:
            hops = " -> ".join(f"{code} {u}" for code, u in homepage_res.redirect_chain)
            lines.append(f"- **Redirect chain:** {hops} -> `{homepage_res.final_url}`")
        else:
            lines.append("- **Redirect chain:** Direct (no redirects on HTTPS request)")

    if http_redirect_res is not None:
        if http_redirect_res.error:
            lines.append(f"- **HTTP -> HTTPS check (`{http_redirect_res.requested_url}`):** Error (`{http_redirect_res.error}`)")
        else:
            loc = http_redirect_res.headers.get("location", "")
            if http_redirect_res.status in (301, 308) and loc.lower().startswith("https://"):
                lines.append(
                    f"- **HTTP -> HTTPS redirect:** **OK** (`{http_redirect_res.status}` -> `{loc}`)"
                )
            elif http_redirect_res.status in (302, 307) and loc.lower().startswith("https://"):
                lines.append(
                    f"- **HTTP -> HTTPS redirect:** Temporary redirect (`{http_redirect_res.status}` -> `{loc}`); prefer permanent `301` or `308`."
                )
            else:
                lines.append(
                    f"- **HTTP -> HTTPS redirect:** **Needs attention** (`{http_redirect_res.requested_url}` returned `{http_redirect_res.status}`, Location: `{loc or 'none'}`)"
                )
    lines.append("")

    # 2. Indexing & On-Page Basics
    lines.append("## 2. Indexing & On-Page Basics (Homepage)")
    noindex_signals = detect_noindex(page.meta_robots, homepage_res.headers)
    if noindex_signals:
        lines.append(f"- **`noindex` detected:** **YES — BLOCKS SEARCH INDEXING** ({'; '.join(noindex_signals)})")
    else:
        lines.append("- **`noindex` check:** None detected in HTML meta robots or `X-Robots-Tag` header.")

    title_len = len(page.title)
    if not page.title:
        title_status = "Missing"
    elif 30 <= title_len <= 65:
        title_status = "Good length"
    else:
        title_status = "Outside 30-65 char readability guide"
    lines.append(f"- **`<title>` ({title_len} chars — {title_status}):** `{page.title or '(missing)'}`")

    desc_len = len(page.meta_description)
    if not page.meta_description:
        desc_status = "Missing"
    elif 70 <= desc_len <= 160:
        desc_status = "Good length"
    else:
        desc_status = "Outside 70-160 char readability guide"
    lines.append(
        f"- **Meta description ({desc_len} chars — {desc_status}):** `{page.meta_description or '(missing)'}`"
    )

    h1_count = len(page.h1s)
    h1_preview = "; ".join(f"`{h[:90]}`" for h in page.h1s[:3]) if page.h1s else "`(none)`"
    h1_note = "OK" if h1_count == 1 else ("Missing H1" if h1_count == 0 else "Multiple H1s — prefer 1 main H1")
    lines.append(f"- **`<h1>` tags ({h1_count} — {h1_note}):** {h1_preview}")

    vp_ok = "width=device-width" in page.viewport.lower()
    lines.append(
        f"- **Mobile viewport (`<meta name=\"viewport\">`):** {'**OK**' if vp_ok else '**Missing or incomplete**'} (`{page.viewport or '(missing)'}`)"
    )

    lines.append(
        f"- **Canonical (`rel=\"canonical\"`):** `{page.canonical or '(missing)'}`"
    )
    lines.append(f"- **HTML `lang` attribute:** `{page.html_lang or '(missing)'}`")
    lines.append(
        f"- **Raw HTML visible words (no JS):** `{page.visible_word_count}` "
        + ("(readable without JavaScript)" if page.visible_word_count >= 50 else "(very low — check if main copy requires JavaScript)")
    )
    lines.append("")

    # 3. Structured Data (JSON-LD)
    lines.append("## 3. Structured Data (JSON-LD)")
    ld_types, ld_errors = parse_json_ld_types(page.json_ld_raw)
    if not page.json_ld_raw:
        lines.append("- **JSON-LD blocks:** None found. Consider adding one clean `LocalBusiness` (or subtype) or `Organization` block matching visible page details.")
    else:
        lines.append(f"- **JSON-LD blocks found:** `{len(page.json_ld_raw)}`")
        lines.append(f"- **Detected `@type` values:** {', '.join(f'`{t}`' for t in ld_types) if ld_types else '(none)'}")
        if ld_errors:
            lines.append(f"- **Syntax errors:** **YES** — {'; '.join(ld_errors)}")
        else:
            lines.append("- **Syntax validity:** Valid JSON")
    lines.append("")

    # 4. Images & Alt Text
    lines.append("## 4. Images & Alt-Text Ratio")
    img_stats = summarize_image_alts(page.images)
    if img_stats["total"] == 0:
        lines.append("- No `<img>` tags found in raw homepage HTML.")
    else:
        lines.append(
            f"- **Total `<img>` tags:** `{img_stats['total']}` | "
            f"Non-empty `alt`: `{img_stats['with_nonempty_alt']}` | "
            f"Empty `alt=\"\"` (decorative): `{img_stats['with_empty_alt']}` | "
            f"Missing `alt` attribute: `{img_stats['missing_alt']}` "
            f"(**{img_stats['with_attr_pct']}%** have an `alt` attribute)"
        )
    lines.append("")

    # 5. robots.txt & AI Crawlers
    lines.append("## 5. `robots.txt` & Search / AI Crawlers")
    if robots_res is None or robots_res.error:
        lines.append(f"- **`/robots.txt`:** Could not fetch ({robots_res.error if robots_res else 'not checked'}).")
    elif robots_res.status != 200 or "html" in robots_res.headers.get("content-type", "").lower():
        lines.append(
            f"- **`/robots.txt`:** Not present as plain text (HTTP `{robots_res.status}`). By default, crawlers may access public pages, but adding a clean `/robots.txt` with a `Sitemap:` line is recommended."
        )
    else:
        groups, declared_sitemaps = parse_robots_txt(robots_res.body)
        lines.append(f"- **`/robots.txt`:** Present (HTTP `200`, `{len(robots_res.body.splitlines())}` lines)")
        if declared_sitemaps:
            lines.append(f"- **Declared `Sitemap:` entries:** {', '.join(f'`{s}`' for s in declared_sitemaps[:5])}")
        else:
            lines.append("- **Declared `Sitemap:` entries:** None listed in `robots.txt`")
        lines.append("")
        lines.append("| Crawler / Token | Category | Root (`/`) Access | Matched Rule |")
        lines.append("| --- | --- | --- | --- |")
        for bot in SEARCH_BOTS:
            st, src = evaluate_bot_root_access(groups, bot)
            lines.append(f"| `{bot}` | Search engine | **{st}** | `{src}` |")
        for bot in AI_SEARCH_BOTS:
            st, src = evaluate_bot_root_access(groups, bot)
            lines.append(f"| `{bot}` | AI search / citations | **{st}** | `{src}` |")
        for bot in AI_TRAINING_BOTS:
            st, src = evaluate_bot_root_access(groups, bot)
            lines.append(f"| `{bot}` | AI model training | {st} | `{src}` |")
    lines.append("")

    # 6. Sitemap
    lines.append("## 6. XML Sitemap")
    if sitemap_res is None:
        lines.append("- Sitemap was not fetched (request budget reached).")
    elif sitemap_res.error:
        lines.append(f"- **Sitemap (`{sitemap_res.requested_url}`):** Fetch error (`{sitemap_res.error}`).")
    elif sitemap_res.status != 200:
        lines.append(f"- **Sitemap (`{sitemap_res.requested_url}`):** Missing or inaccessible (HTTP `{sitemap_res.status}`).")
    else:
        valid, kind_or_err, count = parse_sitemap_xml(sitemap_res.body)
        if valid:
            lines.append(
                f"- **Sitemap (`{sitemap_res.final_url}`):** **Valid XML** (`<{kind_or_err}>` with `{count}` entries)."
            )
        else:
            lines.append(
                f"- **Sitemap (`{sitemap_res.final_url}`):** **Invalid** — {kind_or_err}."
            )
    lines.append("")

    return "\n".join(lines)


def run_audit(raw_target: str, delay_seconds: float = MIN_DELAY_SECONDS) -> str:
    homepage_url, host = normalize_target_url(raw_target)
    fetcher = PoliteFetcher(allowed_host=host, max_requests=MAX_REQUESTS, delay_seconds=delay_seconds)

    homepage_res = fetcher.fetch(homepage_url, follow_redirects=True)
    page = parse_html(homepage_res.body) if homepage_res.body else PageData()

    # Check HTTP -> HTTPS redirect (single non-followed GET on http://)
    http_url = f"http://{host}/"
    http_redirect_res = fetcher.fetch(http_url, follow_redirects=False)

    # Determine canonical base origin for robots.txt and sitemap
    base_parsed = urllib.parse.urlparse(homepage_res.final_url if not homepage_res.error else homepage_url)
    base_origin = f"{base_parsed.scheme}://{base_parsed.netloc}"

    robots_res = fetcher.fetch(f"{base_origin}/robots.txt", follow_redirects=True)

    sitemap_url = f"{base_origin}/sitemap.xml"
    if robots_res.status == 200 and "html" not in robots_res.headers.get("content-type", "").lower():
        _, declared_sitemaps = parse_robots_txt(robots_res.body)
        for candidate in declared_sitemaps:
            cand_host = (urllib.parse.urlparse(candidate).hostname or "").lower()
            if cand_host and _is_same_site(cand_host, host):
                sitemap_url = candidate
                break

    sitemap_res = fetcher.fetch(sitemap_url, follow_redirects=True)

    return render_markdown_report(
        target_domain=host,
        homepage_res=homepage_res,
        http_redirect_res=http_redirect_res,
        page=page,
        robots_res=robots_res,
        sitemap_res=sitemap_res,
        requests_used=fetcher.requests_made,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quick_audit.py",
        description=(
            "Passive, polite SEO & AEO quick audit for a single domain "
            "(Python 3 stdlib only, max 10 GET requests, >=1s delay, Markdown output)."
        ),
    )
    parser.add_argument(
        "target",
        help="Website URL or domain to inspect (e.g. https://example.com or example.com).",
    )
    parser.add_argument(
        "--output",
        "-o",
        metavar="FILE",
        help="Optional file path to save the Markdown report (prints to stdout if omitted).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=MIN_DELAY_SECONDS,
        help=f"Delay in seconds between HTTP requests (minimum and default: {MIN_DELAY_SECONDS}).",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)
    try:
        report = run_audit(args.target, delay_seconds=max(MIN_DELAY_SECONDS, args.delay))
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(report)
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
