"""Scrape every link from the writethedocs.org/guide TOC via /web/scrape/markdown.

The link list comes from the actual page markdown (passed in by the user), not
from a scrape of the seed — earlier scrapes returned a canonicalized variant
without the `/guide/` prefix, and those URLs return 404. The canonical paths
all sit under `/guide/...`.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.context.dev/v1/web/scrape/markdown"
SEED = "https://www.writethedocs.org/guide/"
ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "writethedocs-guide"

# Every unique URL appearing in the seed-page markdown the user supplied.
# Fragments stripped, de-duplicated, kept in source-page order.
LINKS: list[str] = [
    SEED,  # seed
    "https://www.writethedocs.org/conf/berlin/2026/cfp/",
    # How to start writing technical documentation
    "https://www.writethedocs.org/guide/writing/beginners-guide-to-docs/",
    "https://www.writethedocs.org/guide/starting/",
    "https://www.writethedocs.org/guide/writing/mindshare/",
    "https://www.writethedocs.org/guide/writing/docs-principles/",
    "https://www.writethedocs.org/guide/imposter/",
    # Resources for creating documentation
    "https://www.writethedocs.org/guide/writing/style-guides/",
    "https://www.writethedocs.org/guide/writing/accessibility/",
    "https://www.writethedocs.org/guide/writing/reducing-bias/",
    "https://www.writethedocs.org/guide/writing/support-team/",
    "https://www.writethedocs.org/guide/ux-writing/",
    # Approaches to creating documentation
    "https://www.writethedocs.org/guide/docs-as-code/",
    "https://www.writethedocs.org/guide/doc-ops/",
    # Markup languages
    "https://www.writethedocs.org/guide/writing/markdown/",
    "https://www.writethedocs.org/guide/writing/reStructuredText/",
    "https://www.writethedocs.org/guide/writing/xml/",
    "https://www.writethedocs.org/guide/writing/asciidoc/",
    # Documentation tools
    "https://www.writethedocs.org/guide/choosing-tools/",
    "https://www.writethedocs.org/guide/tools/",
    "https://www.writethedocs.org/guide/seo/",
    # API documentation
    "https://www.writethedocs.org/guide/api/api-documentation-tools/",
    # Contributing
    "https://www.writethedocs.org/guide/about/",
    "https://www.writethedocs.org/guide/about/vision/",
    "https://www.writethedocs.org/guide/about/alternatives/",
    "https://www.writethedocs.org/guide/about/community/",
    "https://www.writethedocs.org/guide/contributing/",
    # WTD resources
    "https://www.writethedocs.org/slack/",
    "https://www.writethedocs.org/newsletter/",
    # Sidebar / site content
    "https://www.writethedocs.org/surveys/",
    "https://www.writethedocs.org/book-club/",
    "https://www.writethedocs.org/hiring-guide/",
    "https://www.writethedocs.org/about/stay-connected/",
    "https://www.writethedocs.org/about/about-the-org/",
    "https://www.writethedocs.org/about/events-activities/",
    "https://www.writethedocs.org/about/learning-resources/",
]


def load_api_key() -> str:
    for line in (ROOT / ".env").read_text().splitlines():
        line = line.strip()
        if "=" not in line or line.startswith("#"):
            continue
        k, _, v = line.partition("=")
        if k.strip() == "CONTEXT_API_KEY":
            return v.strip().strip('"').strip("'")
    raise SystemExit("CONTEXT_API_KEY not found")


def slug_for(url: str) -> tuple[str, str]:
    p = urllib.parse.urlsplit(url)
    path = p.path.strip("/")
    if not path:
        return ("", "index.md")
    parts = [seg for seg in path.split("/") if seg]
    safe = [re.sub(r"[^A-Za-z0-9._-]+", "-", seg) or "_" for seg in parts]
    return ("/".join(safe), "index.md")


def scrape(api_key: str, url: str) -> dict:
    q = urllib.parse.urlencode({
        "url": url,
        "includeLinks": "true",
        "useMainContentOnly": "true",
        "timeoutMS": "120000",
    })
    req = urllib.request.Request(
        f"{API}?{q}",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": "contextdev-scraper/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read())


def write_page(url: str, data: dict) -> Path:
    rel_dir, fname = slug_for(url)
    target_dir = OUT_DIR / rel_dir if rel_dir else OUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / fname
    md = data.get("markdown", "")
    front = (
        f"---\n"
        f"url: {url}\n"
        f"scraped_via: context.dev /web/scrape/markdown\n"
        f"---\n\n"
    )
    target.write_text(front + md, encoding="utf-8")
    return target


def safe_scrape(api_key: str, url: str) -> tuple[bool, dict | str]:
    last_err = ""
    for attempt in range(3):
        try:
            return True, scrape(api_key, url)
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            last_err = f"HTTP {e.code}: {body}"
            if e.code == 429:
                time.sleep(15 + attempt * 10)
            elif e.code in (408, 500, 502, 503, 504):
                time.sleep(5 + attempt * 5)
            else:
                # 400 etc. — retry once with a short delay in case it's transient
                if attempt == 0:
                    time.sleep(3)
                else:
                    return False, last_err
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(4)
    return False, last_err


def main() -> int:
    api_key = load_api_key()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    results: list[dict] = []
    for i, url in enumerate(LINKS, 1):
        ok, payload = safe_scrape(api_key, url)
        if ok:
            assert isinstance(payload, dict)
            path = write_page(url, payload)
            rel = path.relative_to(OUT_DIR)
            md_len = len(payload.get("markdown", ""))
            print(f"  [{i}/{len(LINKS)}] ok    {url}  -> {rel}  ({md_len} chars)", flush=True)
            results.append({"url": url, "ok": True, "file": str(rel),
                            "chars": md_len, "error": None})
        else:
            print(f"  [{i}/{len(LINKS)}] FAIL  {url}  :: {payload}", flush=True)
            results.append({"url": url, "ok": False, "file": None,
                            "chars": 0, "error": str(payload)})
        time.sleep(1)  # politeness gap

    (OUT_DIR / "_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    ok_rows = [r for r in results if r["ok"]]
    failed = [r for r in results if not r["ok"]]

    lines = [
        "# Write the Docs — Software documentation guide",
        "",
        "Mirror of the [Write the Docs *Software documentation guide*]"
        f"(<{SEED}>) and every page linked from it, scraped via the",
        "[Context.dev](https://context.dev) `/web/scrape/markdown` endpoint",
        "with `useMainContentOnly=true&includeLinks=true`.",
        "",
        f"{len(ok_rows)} of {len(LINKS)} pages saved successfully.",
        "",
        "## Pages",
        "",
        "| URL | File | Chars |",
        "| --- | --- | --- |",
    ]
    for r in ok_rows:
        lines.append(f"| <{r['url']}> | [`{r['file']}`]({r['file']}) | {r['chars']} |")

    if failed:
        lines += ["", "## Failed", "", "| URL | Error |", "| --- | --- |"]
        for r in failed:
            err = (r["error"] or "").replace("|", "\\|")
            lines.append(f"| <{r['url']}> | `{err}` |")

    lines += [
        "",
        "## How this was generated",
        "",
        "1. URLs were extracted from the seed page markdown (every"
        " `https://www.writethedocs.org/...` link appearing in the"
        f" body of <{SEED}>).",
        "2. Each URL is fetched via",
        "   `GET https://api.context.dev/v1/web/scrape/markdown?url=...&useMainContentOnly=true&includeLinks=true`.",
        "3. Each page is saved at `<url-path>/index.md` relative to this directory,",
        "   with frontmatter listing the source URL.",
        "",
        "Script: [`../scrape_writethedocs.py`](../scrape_writethedocs.py).",
        "",
    ]
    (OUT_DIR / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
