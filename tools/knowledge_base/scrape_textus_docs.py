"""Scrape the TextUs help center (docs.textus.com) into markdown files.

Fetches every article listed in the sitemap, extracts the Intercom article
body, and converts it to markdown under docs/textus/raw/.

Usage (from project root):
    uv run python tools/knowledge_base/scrape_textus_docs.py

Deps: markdownify (direct), beautifulsoup4 + certifi (transitive). The certifi
CA bundle is used explicitly because the venv Python otherwise can't verify
docs.textus.com's TLS cert on macOS.

Pairs with strip_images_and_related.py, which post-processes raw/ into rag/.
"""

import re
import ssl
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import certifi
from bs4 import BeautifulSoup
from markdownify import markdownify

SITEMAP_URL = "https://docs.textus.com/sitemap.xml"
ARTICLE_RE = re.compile(r"https://docs\.textus\.com/en/articles/[^\s<]+")
URL_RE = re.compile(r"/en/articles/(\d+)-(.+)$")
OUTPUT_DIR = Path("docs/textus/raw")
SSL_CTX = ssl.create_default_context(cafile=certifi.where())
MAX_WORKERS = 16


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30, context=SSL_CTX) as resp:
        return resp.read().decode("utf-8", errors="replace")


def article_urls() -> list[str]:
    return ARTICLE_RE.findall(_get(SITEMAP_URL))


def slug_for(url: str, *, with_id: bool) -> str:
    m = URL_RE.search(url)
    if not m:
        return url.rsplit("/", 1)[-1]
    article_id, slug = m.group(1), m.group(2)
    # Two articles can share a slug under different ids — prefix the id for
    # those so neither overwrites the other.
    return f"{article_id}-{slug}" if with_id else slug


def fetch_and_convert(url: str, slug: str) -> tuple[str, str | None, str | None]:
    """Returns (url, output_path_or_None, error_or_None)."""
    try:
        html = _get(url)
    except Exception as e:
        return url, None, f"fetch error: {e}"

    try:
        soup = BeautifulSoup(html, "html.parser")
        title_el = soup.find("h1") or soup.find("title")
        title = title_el.get_text(strip=True) if title_el else slug

        # Intercom wraps the article in .article.intercom-force-break.
        body = (
            soup.select_one("article .article.intercom-force-break")
            or soup.select_one(".article_body")
            or soup.select_one("article")
            or soup.find("main")
        )
        if body is None:
            return url, None, "no article body found"

        for tag in body.select("script, style, nav, aside, button"):
            tag.decompose()

        md_body = markdownify(str(body), heading_style="ATX")
        md_body = re.sub(r"\n{3,}", "\n\n", md_body).strip()

        out_path = OUTPUT_DIR / f"{slug}.md"
        out_path.write_text(
            f"# {title}\n\nSource: {url}\n\n---\n\n{md_body}\n", encoding="utf-8"
        )
        return url, str(out_path), None
    except Exception as e:
        return url, None, f"parse/write error: {e}"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    urls = article_urls()
    print(f"Found {len(urls)} articles in sitemap.", flush=True)

    # Resolve slug collisions up front: any slug used by >1 url gets id-prefixed.
    base_slugs = [slug_for(u, with_id=False) for u in urls]
    dupes = {s for s, n in Counter(base_slugs).items() if n > 1}
    slugs = [slug_for(u, with_id=(s in dupes)) for u, s in zip(urls, base_slugs)]

    ok = fail = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = [pool.submit(fetch_and_convert, u, s) for u, s in zip(urls, slugs)]
        for f in as_completed(futures):
            url, _, err = f.result()
            if err:
                print(f"  FAIL {url}: {err}", flush=True)
                fail += 1
            else:
                ok += 1
    print(f"\nDone. {ok} succeeded, {fail} failed → {OUTPUT_DIR}/", flush=True)


if __name__ == "__main__":
    main()
